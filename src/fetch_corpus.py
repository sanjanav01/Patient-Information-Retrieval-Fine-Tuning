"""Download the corpus sources and write them to data/raw/ in the chunker's format.

Two layers:
  hub        the PCOS guideline recommendations paper (Teede et al. 2023, CC BY-NC 4.0),
             fetched as structured full text from Europe PMC (PMC10477934)
  neighbour  Office on Women's Health pages (US federal public domain)

Run where the network is open (Colab or your own terminal):
    python -m src.fetch_corpus                 # everything
    python -m src.fetch_corpus --only hub      # just the guideline
    python -m src.fetch_corpus --only neighbour

Writes one .md file per source to data/raw/ and a manifest to data/sources.json.
"""
import argparse
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

UA = {"User-Agent": "ml-mlp-final-project/0.1 (student research; contact via GitHub sanjanav01)"}

# ---------------------------------------------------------------- hub: guideline paper
PMCID = "PMC10477934"
HUB_XML = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{PMCID}/fullTextXML"
HUB_SOURCE = ("Teede et al. (2023). Recommendations from the 2023 International Evidence-based "
              "Guideline for the Assessment and Management of Polycystic Ovary Syndrome. "
              "Human Reproduction 38(9). CC BY-NC 4.0")
HUB_URL = "https://doi.org/10.1093/humrep/dead156"

REC_ID = re.compile(r"^\d+(\.\d+){2,3}\.?$")        # 1.8.1, 2.6.1.1, 4.4.4.
SEC_ID = re.compile(r"^(\d+\.\d+)\s+(\S.*)$")         # 1.8 Cardiovascular disease risk
SUB_ID = re.compile(r"^(\d+\.\d+\.\d+)\s+(\S.*)$")   # 2.6.1 Information resources
TOP_ID = re.compile(r"^(\d+)\s+(\S.*)$")              # 1 Screening, diagnostic ...
REC_TYPES = {"EBR", "CR", "PP"}


def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


def parse_guideline_xml(xml_text):
    """Return (markdown, n_recommendations) from the paper's JATS XML.

    The recommendations table has: chapter rows ('1', title), section rows
    ('1.8 Cardiovascular disease risk'), sub-heading rows ('Glycaemic testing'),
    numbered rows [number, type, text, grade] and un-numbered practice points
    [type, text] under 'General principles'.
    """
    soup = BeautifulSoup(xml_text, "xml")
    lines, n_recs, seen = [], 0, set()
    for table in soup.find_all("table"):
        started = False
        for tr in table.find_all("tr"):
            cells = [clean(c.get_text(" ")) for c in tr.find_all(["td", "th"])]
            cells = [c for c in cells if c]
            if not cells:
                continue
            if not started:  # skip everything up to the NO. / TYPE / RECOMMENDATION header
                started = cells[0].upper().startswith("NO") and "RECOMMENDATION" in " ".join(cells).upper()
                continue
            rec_idx = next((i for i, c in enumerate(cells[:2]) if REC_ID.match(c)), None)
            if rec_idx is not None or cells[0] in REC_TYPES:
                rec_no = cells[rec_idx].rstrip(".") if rec_idx is not None else ""
                rest = cells[(rec_idx + 1) if rec_idx is not None else 0:]
                rtype = next((c for c in rest if c in REC_TYPES), "")
                body = [c for c in rest if c not in REC_TYPES]
                text = max(body, key=len) if body else ""  # grade cells are short
                if rec_no and not rtype and len(text) < 120 and rec_no.count(".") == 2:
                    lines += [f"### {rec_no} {text}", ""]   # numbered sub-heading, e.g. 2.6.1
                    continue
                if text:
                    label = " ".join(x for x in (rec_no, f"({rtype})" if rtype else "") if x)
                    lines += [f"{label} {text}", ""]
                    n_recs += 1
                continue
            joined = clean(" ".join(cells))
            if len(joined) >= 160:
                continue
            m = SUB_ID.match(joined)
            if m:
                lines += [f"### {m.group(1)} {m.group(2)}", ""]
            elif SEC_ID.match(joined):
                m = SEC_ID.match(joined)
                if m.group(1) not in seen:
                    seen.add(m.group(1))
                    lines += [f"## {m.group(1)} {m.group(2)}", ""]
            elif TOP_ID.match(joined) and len(cells) <= 2:
                m = TOP_ID.match(joined)
                lines += [f"# {m.group(1)} {m.group(2)}", ""]
            elif len(cells) == 1:
                # 'General principles' opens a chapter; other single cells are sub-headings
                level = "##" if joined.lower().startswith("general principles") else "###"
                lines += [f"{level} {joined}", ""]
    return "\n".join(lines), n_recs


def fetch_hub(raw_dir):
    r = requests.get(HUB_XML, headers=UA, timeout=60)
    r.raise_for_status()
    (raw_dir / "_pcos_guideline.xml").write_text(r.text, encoding="utf-8")  # kept for debugging
    md, n = parse_guideline_xml(r.text)
    out = raw_dir / "pcos_guideline.md"
    out.write_text(f"source: {HUB_SOURCE}\nurl: {HUB_URL}\nlayer: hub\n\n{md}\n", encoding="utf-8")
    print(f"hub: {n} recommendations -> {out}")
    if n < 150:
        print("  WARNING: expected about 250 recommendations. The table layout may differ from "
              "what the parser assumes; data/raw/_pcos_guideline.xml has the raw file.")
    return {"id": "pcos_guideline", "layer": "hub", "url": HUB_URL, "fetched_from": HUB_XML,
            "source": HUB_SOURCE, "n_recommendations": n}


# ---------------------------------------------------------- neighbours: womenshealth.gov
OWH = "https://www.womenshealth.gov"
OWH_INDEX = f"{OWH}/a-z-topics"

# Pages confirmed to exist (found by search on 2026-11-17)
SEED_URLS = [
    f"{OWH}/a-z-topics/polycystic-ovary-syndrome",
    f"{OWH}/a-z-topics/depression",
    f"{OWH}/a-z-topics/thyroid-disease",
    f"{OWH}/a-z-topics/insomnia",
    f"{OWH}/a-z-topics/infertility",
    f"{OWH}/a-z-topics/ovarian-cysts",
    f"{OWH}/a-z-topics/birth-control-methods",
    f"{OWH}/menstrual-cycle/period-problems",
    f"{OWH}/menstrual-cycle/your-menstrual-cycle-and-your-health",
    f"{OWH}/healthy-weight/weight-fertility-and-pregnancy",
    f"{OWH}/heart-disease-and-stroke/heart-disease/heart-disease-risk-factors/health-conditions",
]

# Extra topics picked up from the A-Z index by link text (case-insensitive substring match)
INDEX_KEYWORDS = [
    "anxiety", "diabetes", "sleep", "heart disease", "healthy weight", "overweight",
    "eating disorder", "anorexia", "bulimia", "binge", "body image", "menopause",
    "acne", "hair loss", "depression during and after pregnancy", "endometriosis",
    "uterine cancer", "high blood pressure", "hashimoto", "irritable bowel", "migraine",
    "healthy eating", "physical activity", "stress and your health",
]
EXCLUDE = ["caregiver", "migraine"]
LANDING_WORDS = 400      # shorter pages are treated as landing pages and expanded
MAX_CHILDREN = 8         # sub-pages followed per landing page

SKIP_HEADINGS = re.compile(
    r"^(sources?|references?|did we answer your question|more information|"
    r"for more information|related information|page last updated)", re.I)


def html_to_markdown(html):
    """Extract headings, paragraphs and list items from the page's main content."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "form", "noscript"]):
        tag.decompose()
    main = (soup.find("main") or soup.find(attrs={"role": "main"})
            or soup.find("article") or soup.body or soup)
    title = clean(main.find("h1").get_text(" ")) if main.find("h1") else ""
    lines, skipping = [], False
    for el in main.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
        text = clean(el.get_text(" "))
        if not text:
            continue
        if el.name in {"h1", "h2", "h3", "h4"}:
            skipping = bool(SKIP_HEADINGS.match(text))
            if not skipping:
                lines += ["#" * int(el.name[1]) + " " + text, ""]
        elif not skipping:
            if el.name == "li" and el.find(["p", "li"]):
                continue  # nested content is emitted by its own element
            if re.match(r"^\d+\.?\s+\S.*\(\d{4}\)", text):
                continue  # numbered citation
            lines += [("- " if el.name == "li" else "") + text, ""]
    return title, "\n".join(lines)


def child_links(html, url):
    """Links in a landing page's main content that sit underneath its own path."""
    soup = BeautifulSoup(html, "lxml")
    main = soup.find("main") or soup.find(attrs={"role": "main"}) or soup.body or soup
    base = urlparse(url).path.rstrip("/") + "/"
    out = []
    for a in main.find_all("a", href=True):
        child = urljoin(url, a["href"]).split("#")[0].split("?")[0].rstrip("/")
        pu = urlparse(child)
        if pu.netloc.endswith("womenshealth.gov") and pu.path.startswith(base) and child not in out:
            out.append(child.replace("https://womenshealth.gov", OWH))
    return out[:MAX_CHILDREN]


def slug(url):
    path = urlparse(url).path.strip("/")
    return "owh_" + re.sub(r"[^a-z0-9]+", "_", path.lower()).strip("_")


def index_links():
    """Topic links on the A-Z index whose text matches a keyword."""
    r = requests.get(OWH_INDEX, headers=UA, timeout=60)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")
    found = {}
    for a in soup.find_all("a", href=True):
        text = clean(a.get_text(" ")).lower()
        if text and any(k in text for k in INDEX_KEYWORDS) and not any(x in text for x in EXCLUDE):
            url = urljoin(OWH, a["href"]).split("#")[0].split("?")[0]
            if urlparse(url).netloc.endswith("womenshealth.gov") and "/espanol" not in url:
                found[url.replace("https://womenshealth.gov", OWH)] = text
    return found


def fetch_neighbours(raw_dir, pause=1.0):
    for old in raw_dir.glob("owh_*.md"):
        old.write_text("", encoding="utf-8")  # emptied, then skipped by the chunker
    urls = {u: "seed" for u in SEED_URLS}
    try:
        for u, text in index_links().items():
            urls.setdefault(u, f"index: {text}")
    except requests.RequestException as e:
        print(f"neighbour: could not read the A-Z index ({e}); using seed pages only")
    manifest, queue, done = [], sorted(urls.items()), set()
    while queue:
        url, why = queue.pop(0)
        if url in done:
            continue
        done.add(url)
        try:
            r = requests.get(url, headers=UA, timeout=60)
            r.raise_for_status()
        except requests.RequestException as e:
            print(f"  skip {url}: {e}")
            continue
        title, md = html_to_markdown(r.text)
        words = len(md.split())
        if words < LANDING_WORDS:
            kids = [k for k in child_links(r.text, url) if k not in done] if not why.startswith("child") else []
            print(f"  landing page ({words} words), following {len(kids)} sub-pages: {url}")
            queue += [(k, f"child of {urlparse(url).path}") for k in kids]
            time.sleep(pause)
            continue
        sid = slug(url)
        (raw_dir / f"{sid}.md").write_text(
            f"source: Office on Women's Health - {title} (public domain)\nurl: {url}\n"
            f"layer: neighbour\n\n{md}\n", encoding="utf-8")
        manifest.append({"id": sid, "layer": "neighbour", "url": url, "title": title,
                         "words": words, "selected_by": why})
        print(f"  {words:5d} words  {sid}")
        time.sleep(pause)
    print(f"neighbour: {len(manifest)} pages")
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--manifest", default="data/sources.json")
    ap.add_argument("--only", choices=["hub", "neighbour"])
    args = ap.parse_args()
    raw_dir = Path(args.raw)
    raw_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    if args.only in (None, "hub"):
        manifest.append(fetch_hub(raw_dir))
    if args.only in (None, "neighbour"):
        manifest += fetch_neighbours(raw_dir)
    Path(args.manifest).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"manifest -> {args.manifest}")


if __name__ == "__main__":
    main()
