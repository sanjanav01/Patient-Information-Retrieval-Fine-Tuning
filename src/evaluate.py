"""Evaluate a retriever on the test set under each query condition.

Test items sit on a two-by-two grid (the `cell` field):

                         topic has a guideline link     topic has no link
  linking fact present   B  linked_fact_present         A  unlinked_pcos
  linking fact absent    C  linked_fact_absent          A  unlinked_nearmiss

Metrics, per condition:
  recall@1, recall@5, mrr@10, ndcg@10   rank of the best correct passage
  prefers_correct                       B and C only: is the correct passage ranked above the
                                        contrasting one (guideline vs generic)? This is the
                                        direct measure of "did the model read the record".
  overlink                              C only: the guideline passage outranks the generic one
                                        for a patient who lacks the linking fact.
  generic@5, both@5                     N only (questions that name PCOS): a generic passage is in
                                        the top 5; a guideline AND a generic passage are both in
                                        the top 5. For N items recall@5 refers to the guideline.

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

METRICS = ["recall@1", "recall@5", "mrr@10", "ndcg@10", "prefers_correct", "overlink",
           "generic@5", "both@5"]


def best_rank(ids, ranked_pos):
    """1-based rank of the best-placed passage among ids (None if ids is empty)."""
    ranks = [ranked_pos[i] for i in ids if i in ranked_pos]
    return min(ranks) if ranks else None


def item_metrics(item, ranked):
    pos = {pid: i + 1 for i, pid in enumerate(ranked)}
    r = best_rank(item["gold_passage_ids"], pos)
    row = {
        "gold_rank": r,
        "recall@1": float(r is not None and r <= 1),
        "recall@5": float(r is not None and r <= 5),
        "mrr@10": 1.0 / r if r is not None and r <= 10 else 0.0,
        "ndcg@10": 1.0 / math.log2(r + 1) if r is not None and r <= 10 else 0.0,
        "prefers_correct": None, "overlink": None, "generic@5": None, "both@5": None,
    }
    also = item.get("also_gold_ids") or []
    if also:
        g = best_rank(also, pos)
        row["generic_rank"] = g
        row["generic@5"] = float(g is not None and g <= 5)
        row["both@5"] = row["recall@5"] * row["generic@5"]
    contrast = item.get("contrast_passage_ids") or []
    if contrast:
        c = best_rank(contrast, pos)
        row["contrast_rank"] = c
        row["prefers_correct"] = float(r is not None and (c is None or r < c))
        if item["type"] == "C":
            row["overlink"] = 1.0 - row["prefers_correct"]
    return row


def validate(test, corpus_ids, records):
    problems = []
    for it in test:
        iid = it.get("item_id", "?")
        if it.get("type") not in {"A", "B", "C", "N"}:
            problems.append(f"{iid}: type must be A, B, C or N")
        if not it.get("gold_passage_ids"):
            problems.append(f"{iid}: no gold_passage_ids")
        for pid in (it.get("gold_passage_ids", []) + (it.get("contrast_passage_ids") or [])
                    + (it.get("also_gold_ids") or [])):
            if pid not in corpus_ids:
                problems.append(f"{iid}: passage {pid} not in corpus")
        if set(it.get("gold_passage_ids", [])) & set(it.get("contrast_passage_ids") or []):
            problems.append(f"{iid}: a passage is both gold and contrast")
        rec = records.get(it.get("patient_id"))
        if rec is None:
            problems.append(f"{iid}: patient {it.get('patient_id')} not in records")
            continue
        fact_ids = {f["fact_id"] for f in rec["facts"]}
        for fid in it.get("relevant_fact_ids") or []:
            if fid not in fact_ids:
                problems.append(f"{iid}: fact {fid} not in record {it['patient_id']}")
        if it.get("type") == "B" and not it.get("relevant_fact_ids"):
            problems.append(f"{iid}: type B needs relevant_fact_ids")
        if it.get("type") == "C" and not it.get("contrast_passage_ids"):
            problems.append(f"{iid}: type C needs contrast_passage_ids (the guideline passage)")
    if problems:
        raise SystemExit("Test set problems:\n  " + "\n  ".join(problems[:30]))


def summarise(per_item, by):
    cols = [m for m in METRICS if m in per_item]
    g = per_item.groupby(by, sort=False)
    return g[cols].mean().join(g.size().rename("n")).reset_index()


def run_eval(corpus, records, test, retriever, conditions, select_model=None):
    """Return (per-item DataFrame, summary by condition and type)."""
    rows = []
    for cond in conditions:
        queries = [
            build_query(it["question"], records[it["patient_id"]], cond, model=select_model,
                        relevant_fact_id=it.get("relevant_fact_ids"))
            for it in test
        ]
        ranked_lists = retriever.search(queries, k=len(corpus))   # full ranking
        for it, ranked in zip(test, ranked_lists):
            rows.append({
                "condition": cond, "item_id": it["item_id"], "type": it["type"],
                "cell": it.get("cell", ""), "link_id": it.get("link_id", ""),
                "link_split": it.get("link_split", ""), "near_miss_kind": it.get("near_miss_kind"),
                **item_metrics(it, ranked), "top5": ranked[:5],
            })
    per_item = pd.DataFrame(rows)
    for m in ("prefers_correct", "overlink", "generic@5", "both@5"):
        per_item[m] = pd.to_numeric(per_item[m], errors="coerce")
    return per_item, summarise(per_item, ["condition", "type"])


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
    ap.add_argument("--select-model", default=None,
                    help="model that picks facts for the 'selected' condition (dense only). "
                         "Default: the retriever itself. Pass the base model when evaluating a "
                         "fine-tuned one, so fact selection is the same in every comparison.")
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
        if args.select_model and args.select_model != args.model:
            from sentence_transformers import SentenceTransformer
            select_model = SentenceTransformer(args.select_model).float()

    per_item, summary = run_eval(corpus, records, test, retriever, args.conditions,
                                 select_model=select_model)
    by_cell = summarise(per_item, ["condition", "cell", "link_split"])

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out, index=False)
    by_cell.to_csv(out.with_name(out.stem + "_by_cell.csv"), index=False)
    ranks_path = out.with_name("ranks_" + out.stem + ".jsonl")
    with ranks_path.open("w", encoding="utf-8") as fh:
        for rec in per_item.to_dict(orient="records"):
            fh.write(json.dumps({k: (None if isinstance(v, float) and math.isnan(v) else v)
                                 for k, v in rec.items()}) + "\n")

    print(f"{len(corpus)} passages, {len(test)} test items, retriever={args.retriever}")
    print(summary.round(3).to_string(index=False))
    print(f"\nsummary -> {out}\nby cell -> {out.with_name(out.stem + '_by_cell.csv')}\n"
          f"per-item ranks -> {ranks_path}")


if __name__ == "__main__":
    main()
