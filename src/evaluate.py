"""Evaluate a retriever on the test set under each query condition.

Reports Recall@1, Recall@5, MRR@10 and nDCG@10 by condition and question type, plus the
over-linking rate on type C (share of items where the lure passage outranks the gold one).

Usage:
    python -m src.evaluate --retriever bm25 --out results/pilot_bm25.csv
    python -m src.evaluate --retriever dense --model Qwen/Qwen3-Embedding-0.6B \
        --out results/pilot_dense.csv
"""
import argparse
import json
import math
from pathlib import Path

import pandas as pd

from .records import CONDITIONS, build_query, load_jsonl, load_records
from .retrievers import BM25Retriever, DenseRetriever


def rank_of(pid, ranked):
    """1-based rank of pid in the ranked list, or None if absent."""
    return ranked.index(pid) + 1 if pid in ranked else None


def item_metrics(item, ranked):
    r = rank_of(item["gold_passage_id"], ranked)
    row = {
        "gold_rank": r,
        "recall@1": float(r is not None and r <= 1),
        "recall@5": float(r is not None and r <= 5),
        "mrr@10": 1.0 / r if r is not None and r <= 10 else 0.0,
        "ndcg@10": 1.0 / math.log2(r + 1) if r is not None and r <= 10 else 0.0,
    }
    lure = item.get("lure_passage_id")
    if lure:
        lr = rank_of(lure, ranked)
        row["lure_rank"] = lr
        # Over-linked when the lure is retrieved and sits above the gold passage.
        row["overlink"] = float(lr is not None and (r is None or lr < r))
    return row


def validate(test, corpus_ids, records):
    problems = []
    for it in test:
        if it["type"] not in {"A", "B", "C"}:
            problems.append(f"{it['item_id']}: type must be A, B or C")
        if it["gold_passage_id"] not in corpus_ids:
            problems.append(f"{it['item_id']}: gold passage {it['gold_passage_id']} not in corpus")
        if it.get("lure_passage_id") and it["lure_passage_id"] not in corpus_ids:
            problems.append(f"{it['item_id']}: lure passage {it['lure_passage_id']} not in corpus")
        rec = records.get(it["patient_id"])
        if rec is None:
            problems.append(f"{it['item_id']}: patient {it['patient_id']} not in records")
        elif it.get("relevant_fact_id") and it["relevant_fact_id"] not in {f["fact_id"] for f in rec["facts"]}:
            problems.append(f"{it['item_id']}: fact {it['relevant_fact_id']} not in record {it['patient_id']}")
        if it["type"] == "B" and not it.get("relevant_fact_id"):
            problems.append(f"{it['item_id']}: type B needs relevant_fact_id")
        if it["type"] == "C" and not it.get("lure_passage_id"):
            problems.append(f"{it['item_id']}: type C needs lure_passage_id")
    if problems:
        raise SystemExit("Test set problems:\n  " + "\n  ".join(problems))


def run_eval(corpus, records, test, retriever, conditions, k=10, select_model=None):
    """Return (per-item DataFrame, summary DataFrame)."""
    rows = []
    for cond in conditions:
        queries = [
            build_query(
                it["question"], records[it["patient_id"]], cond,
                model=select_model, relevant_fact_id=it.get("relevant_fact_id"),
            )
            for it in test
        ]
        ranked_lists = retriever.search(queries, k=max(k, 10))
        for it, ranked in zip(test, ranked_lists):
            rows.append({
                "condition": cond, "item_id": it["item_id"], "type": it["type"],
                "topic": it.get("topic", ""), **item_metrics(it, ranked),
                "top5": ranked[:5],
            })
    per_item = pd.DataFrame(rows)
    metric_cols = ["recall@1", "recall@5", "mrr@10", "ndcg@10"]
    if "overlink" in per_item:
        metric_cols.append("overlink")
    summary = (
        per_item.groupby(["condition", "type"], sort=False)[metric_cols].mean()
        .join(per_item.groupby(["condition", "type"], sort=False).size().rename("n"))
        .reset_index()
    )
    return per_item, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="data/corpus.jsonl")
    ap.add_argument("--records", default="data/records.jsonl")
    ap.add_argument("--test", default="data/test.jsonl")
    ap.add_argument("--retriever", choices=["bm25", "dense"], default="bm25")
    ap.add_argument("--model", default="Qwen/Qwen3-Embedding-0.6B",
                    help="HF id or checkpoint path (dense only)")
    ap.add_argument("--conditions", nargs="+", default=CONDITIONS, choices=CONDITIONS)
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--out", default="results/eval.csv")
    args = ap.parse_args()

    corpus = load_jsonl(args.corpus)
    records = load_records(args.records)
    test = load_jsonl(args.test)
    validate(test, {p["passage_id"] for p in corpus}, records)

    if args.retriever == "bm25":
        retriever, select_model = BM25Retriever(corpus), None
    else:
        retriever = DenseRetriever(corpus, args.model, batch_size=args.batch_size)
        select_model = retriever.model  # the same model picks facts for 'selected'

    per_item, summary = run_eval(corpus, records, test, retriever, args.conditions,
                                 select_model=select_model)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out, index=False)
    ranks_path = out.with_name("ranks_" + out.stem + ".jsonl")
    with ranks_path.open("w", encoding="utf-8") as fh:
        for rec in per_item.to_dict(orient="records"):
            fh.write(json.dumps(rec, default=lambda v: None) + "\n")

    print(f"{len(corpus)} passages, {len(test)} test items, retriever={args.retriever}")
    print(summary.round(3).to_string(index=False))
    print(f"\nsummary -> {out}\nper-item ranks -> {ranks_path}")


if __name__ == "__main__":
    main()
