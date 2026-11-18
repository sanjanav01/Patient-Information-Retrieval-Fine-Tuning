"""Build and check the link inventory (the answer key for cross-system questions).

Reads   data/links_source.json  hand-written links (record facts, topic, guideline recs)
        data/corpus.jsonl       the chunked corpus
Writes  data/links.jsonl        one row per link, with the gold passage located and
                                competing generic passages suggested
        data/links_review.md    a table for human review

The model never sees this file. It is used to generate records and questions, and to
supply gold labels for evaluation.

Usage:
    python -m src.links
"""
import argparse
import json
import re
from pathlib import Path

from .records import FACT_TYPES, SYSTEMS, load_jsonl
from .retrievers import BM25Retriever


def find_gold(hub, rec):
    """The hub passage that contains recommendation number `rec` (e.g. '1.10.1')."""
    pat = re.compile(r"(?<![\d.])" + re.escape(rec) + r" \((EBR|CR|PP)\)")
    hits = [p for p in hub if pat.search(p["text"])]
    return hits[0] if len(hits) == 1 else None


def rec_text(passage, rec):
    """The text of one recommendation inside a passage, for the review table."""
    m = re.search(r"(?<![\d.])" + re.escape(rec) + r" \((?:EBR|CR|PP)\) (.*?)(?= \d+\.\d+\.\d+(?:\.\d+)? \((?:EBR|CR|PP)\)|$)",
                  passage["text"])
    return m.group(1).strip() if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default="data/links_source.json")
    ap.add_argument("--corpus", default="data/corpus.jsonl")
    ap.add_argument("--out", default="data/links.jsonl")
    ap.add_argument("--review", default="data/links_review.md")
    ap.add_argument("--n-generic", type=int, default=3)
    args = ap.parse_args()

    src = json.loads(Path(args.source).read_text(encoding="utf-8"))
    corpus = load_jsonl(args.corpus)
    hub = [p for p in corpus if p.get("layer") == "hub"]
    neighbours = [p for p in corpus if p.get("layer") == "neighbour"]
    by_id = {p["passage_id"]: p for p in corpus}
    bm25 = BM25Retriever(neighbours)

    problems, rows = [], []
    for link in src["links"]:
        lid = link["link_id"]
        golds = {rec: find_gold(hub, rec) for rec in link["support_recs"]}
        missing = [r for r, g in golds.items() if g is None]
        gold_ids = sorted({g["passage_id"] for g in golds.values() if g})
        if missing:
            problems.append(f"{lid}: recommendation(s) {missing} not found in exactly one hub passage")
        if len(gold_ids) > 1:
            problems.append(f"{lid}: support_recs span several passages {gold_ids}; keep one passage per link")
        if link.get("twin", "none") not in {"drop_hub", "none"}:
            problems.append(f"{lid}: twin must be drop_hub or none")
        if link["split"] not in {"train", "heldout"}:
            problems.append(f"{lid}: split must be train or heldout")
        facts = ([] if link.get("no_hub_fact") else [src["hub_fact"]]) + link["extra_facts"]
        for f in facts:
            if f["system"] not in SYSTEMS or f["type"] not in FACT_TYPES:
                problems.append(f"{lid}: fact has unknown system/type: {f['system']}/{f['type']}")
        fact_blocks = {f["icd_block"] for f in facts}
        if link["topic_icd_block"] in fact_blocks and len(fact_blocks) == 1:
            problems.append(f"{lid}: topic and record fact share ICD block {link['topic_icd_block']} (not cross-system)")

        generic = bm25.search([link["generic_query"]], k=args.n_generic)[0]
        row = {
            "link_id": lid, "group": link["group"], "split": link["split"],
            "twin": link.get("twin", "none"), "has_hub_fact": not link.get("no_hub_fact", False),
            "record_facts": facts,
            "topic": link["topic"], "topic_system": link["topic_system"],
            "topic_icd_block": link["topic_icd_block"],
            "example_question": link["example_question"],
            "gold_passage_id": gold_ids[0] if gold_ids else None,
            "support_recs": link["support_recs"],
            "generic_passage_ids": generic,     # what a retriever falls back on without the record
            "mentions_pcos": [g for g in generic if re.search(r"pcos|polycystic", by_id[g]["text"], re.I)],
            "reviewed": False,
        }
        rows.append(row)

    # A held-out link must not share its gold passage with a training link.
    train_gold = {r["gold_passage_id"] for r in rows if r["split"] == "train"}
    for r in rows:
        if r["split"] == "heldout" and r["gold_passage_id"] in train_gold:
            problems.append(f"{r['link_id']}: held-out link shares gold passage {r['gold_passage_id']} with a training link")

    Path(args.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

    md = ["# Link inventory - review sheet", "",
          "For each row check: (1) the guideline text really supports the link, (2) the example "
          "question does not name the answer, (3) the generic passage is a sensible fallback and "
          "does not itself state the link. Then set `reviewed` to true in links.jsonl or tell Claude "
          "what to change.", ""]
    for r in rows:
        gold = by_id.get(r["gold_passage_id"])
        md += [f"## {r['link_id']} ({r['split']}) - {r['topic']}", "",
               "**Record facts:** " + "; ".join(f"{f['text']} [{f['system']}, {f['icd_block']}]" for f in r["record_facts"]),
               "", f"**Question topic:** {r['topic']} [{r['topic_system']}, {r['topic_icd_block']}]",
               "", f"**Example question:** {r['example_question']}", ""]
        if gold:
            md += [f"**Gold passage:** `{gold['passage_id']}` - {gold['heading'].split(' > ')[-1]}", ""]
            md += [f"- {rec}: {rec_text(gold, rec)}" for rec in r["support_recs"]] + [""]
        md += ["**Generic fallback candidates:**", ""]
        for g in r["generic_passage_ids"]:
            flag = "  (mentions PCOS - check it does not answer the question)" if g in r["mentions_pcos"] else ""
            md += [f"- `{g}` - {by_id[g]['heading']}{flag}"]
        md += [""]
    Path(args.review).write_text("\n".join(md), encoding="utf-8")

    groups = {r["group"] for r in rows}
    held = [r for r in rows if r["split"] == "heldout"]
    print(f"{len(rows)} links over {len(groups)} guideline sections; "
          f"{len(rows) - len(held)} train, {len(held)} held-out -> {args.out}")
    print(f"review sheet -> {args.review}")
    if problems:
        print("\nPROBLEMS TO FIX:\n  " + "\n  ".join(problems))


if __name__ == "__main__":
    main()
