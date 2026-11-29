"""Split raw source pages into passages"""
import argparse
import json
import re
from pathlib import Path


# OWH PCOS page excluded, it restates links the guideline covers
EXCLUDE_STEMS = {"owh_a_z_topics_polycystic_ovary_syndrome"}


def read_page(path: Path):
    source, url, layer, body = path.stem, "", "", []
    for line in path.read_text(encoding="utf-8").splitlines():
        low = line.lower()
        if low.startswith("source:") and not body:
            source = line.split(":", 1)[1].strip()
        elif low.startswith("url:") and not body:
            url = line.split(":", 1)[1].strip()
        elif low.startswith("layer:") and not body:
            layer = line.split(":", 1)[1].strip()
        else:
            body.append(line)
    return source, url, layer, body


def split_sections(lines):
    """yield heading path and paragraphs for each heading"""
    path, paras, buf = [], [], []

    def flush_para():
        if buf:
            paras.append(" ".join(buf).strip())
            buf.clear()

    for line in lines:
        m = re.match(r"^(#+)\s+(.*)", line)
        if m:
            flush_para()
            if paras:
                yield " > ".join(path), list(paras)
                paras.clear()
            level = len(m.group(1))
            path = path[: level - 1] + [m.group(2).strip()]
        elif line.strip():
            buf.append(line.strip())
        else:
            flush_para()
    flush_para()
    if paras:
        yield " > ".join(path), list(paras)


def pack(paragraphs, max_words, min_words):
    """group paragraphs into chunks of at most max_words"""
    chunks, cur, n = [], [], 0
    for p in paragraphs:
        w = len(p.split())
        if cur and n + w > max_words:
            chunks.append(" ".join(cur))
            cur, n = [], 0
        cur.append(p)
        n += w
    if cur:
        tail = " ".join(cur)
        if chunks and n < min_words:
            chunks[-1] = chunks[-1] + " " + tail
        else:
            chunks.append(tail)
    return chunks


def merge_short(page_rows, min_words, max_words):
    """fold short passages into the previous passage of the same page"""
    merged = []
    for r in page_rows:
        n = len(r["text"].split())
        if merged and n < min_words and len(merged[-1]["text"].split()) + n <= max_words + min_words:
            label = r["heading"].split(" > ")[-1]
            merged[-1]["text"] += f" {label}: {r['text']}"
        else:
            merged.append(r)
    stem = page_rows[0]["passage_id"].rsplit("_", 1)[0] if page_rows else ""
    for i, r in enumerate(merged):
        r["passage_id"] = f"{stem}_{i:03d}"
    return merged


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw")
    ap.add_argument("--out", default="data/corpus.jsonl")
    ap.add_argument("--max-words", type=int, default=250)
    ap.add_argument("--min-words", type=int, default=40)
    args = ap.parse_args()

    files = sorted(
        p for p in Path(args.raw).iterdir()
        if p.suffix in {".md", ".txt"} and p.name != "README.md" and not p.name.startswith("_")
        and p.stem not in EXCLUDE_STEMS
    )
    rows = []
    pages = [(f, *read_page(f)) for f in files]
    real = [p for p in pages if not p[1].upper().startswith("PLACEHOLDER") and any(l.strip() for l in p[4])]
    pages = real or pages  # placeholders only when no real pages exist
    for f, source, url, layer, lines in pages:
        k = 0
        first_row = len(rows)
        for heading, paras in split_sections(lines):
            for text in pack(paras, args.max_words, args.min_words):
                rows.append({
                    # ids from file name so new sources never renumber others
                    "passage_id": f"{f.stem}_{k:03d}",
                    "layer": layer,
                    "source": source,
                    "url": url,
                    "heading": heading,
                    "text": text,
                })
                k += 1
        if layer != "hub":
            rows[first_row:] = merge_short(rows[first_row:], args.min_words, args.max_words)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    words = [len(r["text"].split()) for r in rows]
    print(f"{len(pages)} files -> {len(rows)} passages -> {out}")
    by_layer = {}
    for r in rows:
        by_layer[r["layer"] or "unlabelled"] = by_layer.get(r["layer"] or "unlabelled", 0) + 1
    print("passages by layer:", by_layer)
    if words:
        print(f"words per passage: min {min(words)}, mean {sum(words) / len(words):.0f}, max {max(words)}")


if __name__ == "__main__":
    main()
