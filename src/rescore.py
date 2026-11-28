"""Recompute scores from the saved top-5 lists, with and without the completed labels.

Inputs
  results/ranks_all.csv     one line per run x record format x item:
                            run;condition;item_id;gold_rank;contrast_rank;top5
                            (top5 = line numbers in data/corpus.jsonl; printed by notebook 04)
  data/test.jsonl           the test items and their original correct passages
  data/pool_judgments.json  label completion: extra passages judged acceptable

Outputs
  results/rescored.csv          every run x format x item type, original and completed labels
  results/rescored_by_cell.csv  the same by grid cell and link split
  results/rescored_items.csv    per item (completed labels), for error analysis

No GPU needed. Label completion can only add correct passages, so a score can rise or stay
the same, never fall. A passage is only ever added if it was judged; it does not have to have
been retrieved by the run being scored.

Usage:
    python -m src.rescore
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

from .records import load_jsonl

METRICS = ["recall@1", "recall@5", "prefers_correct", "generic@5", "both@5"]


def load_pooled(path="data/pool_judgments.json"):
    """item_id -> (extra correct passages, extra 'also' passages for named questions)."""
    extra = {}
    for j in json.loads(Path(path).read_text(encoding="utf-8"))["judgments"]:
        if not j["accept"]:
            continue
        for item_id in j["items"]:
            is_named = item_id.startswith("N-")
            # named questions keep two lists: guideline passages and general passages
            extra.setdefault(item_id, (set(), set()))[1 if (is_named and j["layer"] != "hub") else 0].add(j["passage_id"])
    return extra


def score(item, top5, gold_rank, contrast_rank, extra_gold=(), extra_also=()):
    def best(ids, known_rank=None):
        ranks = [top5.index(p) + 1 for p in ids if p in top5]
        if known_rank is not None:
            ranks.append(known_rank)
        return min(ranks) if ranks else None

    g = best(list(item["gold_passage_ids"]) + list(extra_gold), gold_rank)
    row = {"recall@1": float(g == 1), "recall@5": float(g is not None and g <= 5),
           "prefers_correct": None, "generic@5": None, "both@5": None, "best_rank": g}
    if item["type"] in ("B", "C") and contrast_rank is not None and g is not None:
        row["prefers_correct"] = float(g < contrast_rank)
    if item["type"] == "N":
        a = best(list(item.get("also_gold_ids") or []) + list(extra_also))
        row["generic@5"] = float(a is not None)
        row["both@5"] = row["recall@5"] * row["generic@5"]
    return row


def mean(vals):
    vals = [v for v in vals if v is not None]
    return round(sum(vals) / len(vals), 4) if vals else ""


def main():
    corpus_ids = [p["passage_id"] for p in load_jsonl("data/corpus.jsonl")]
    test = {t["item_id"]: t for t in load_jsonl("data/test.jsonl")}
    pooled = load_pooled()
    num = lambda s: None if s in ("None", "") else int(float(s))

    rows = []
    for line in Path("results/ranks_all.csv").read_text().splitlines():
        run, cond, item_id, gold_rank, contrast_rank, top5 = line.split(";")
        item = test[item_id]
        top5 = [corpus_ids[int(i)] for i in top5.split("|")]
        base = {"run": run, "condition": cond, "item_id": item_id, "type": item["type"],
                "cell": item["cell"], "link_split": item["link_split"],
                "near_miss_kind": item.get("near_miss_kind") or ""}
        for labels, (eg, ea) in (("original", ((), ())), ("completed", pooled.get(item_id, ((), ())))):
            rows.append({**base, "labels": labels,
                         **score(item, top5, num(gold_rank), num(contrast_rank), eg, ea)})

    def aggregate(keys, out):
        groups = defaultdict(list)
        for r in rows:
            groups[tuple(r[k] for k in keys)].append(r)
        with open(out, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(keys + ["n"] + METRICS)
            for key in sorted(groups):
                g = groups[key]
                w.writerow(list(key) + [len(g)] + [mean([r[m] for r in g]) for m in METRICS])

    aggregate(["labels", "run", "condition", "type"], "results/rescored.csv")
    aggregate(["labels", "run", "condition", "cell", "link_split"], "results/rescored_by_cell.csv")
    with open("results/rescored_items.csv", "w", newline="") as fh:
        cols = ["run", "condition", "item_id", "cell", "link_split", "near_miss_kind",
                "best_rank", "recall@5", "prefers_correct", "generic@5", "both@5"]
        w = csv.writer(fh)
        w.writerow(cols)
        for r in rows:
            if r["labels"] == "completed":
                w.writerow([r[c] if r[c] is not None else "" for c in cols])
    n_items = len({r["item_id"] for r in rows})
    print(f"{len(rows) // 2} scored rows, {n_items} items, {len(pooled)} items gained labels "
          f"-> results/rescored*.csv")


if __name__ == "__main__":
    main()
