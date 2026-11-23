"""Build the fine-tuning set: data/train.jsonl.

Three kinds of example, mirroring the test grid but built only from training material:

  B  linked question + record WITH the linking fact   positive = guideline passage
                                                      hard negative = generic passage
  C  same question + TWIN record (near-miss fact)     positive = generic passage
                                                      hard negative = guideline passage
  A  question on a topic no link covers + any record  positive = its own passage

B and C together are the lesson: the same question has a different answer depending on what
the record says. A is the counterweight: most questions do not depend on the record at all.

Leakage rules (checked below, the script stops if one fails):
  * only training links, training records and data/train_questions_source.json are used;
  * no training question repeats a test question;
  * no passage tied to a held-out link (its guideline passage or its generic passages) and no
    correct passage of a test "unlinked" item is ever a positive or a hard negative.

'A' questions are the question-style section headings of the neighbour pages ("How is bulimia
treated?"), paired with the first passage under that heading.

Usage:
    python -m src.make_train
"""
import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

from .records import load_jsonl, load_records


def norm(q):
    return re.sub(r"[^a-z0-9]+", " ", q.lower()).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--records-per-unlinked", type=int, default=2,
                    help="records paired with each unlinked question (half with PCOS, half twins)")
    ap.add_argument("--out", default="data/train.jsonl")
    args = ap.parse_args()
    rng = random.Random(args.seed)

    corpus = load_jsonl("data/corpus.jsonl")
    by_id = {p["passage_id"]: p for p in corpus}
    links = {l["link_id"]: l for l in load_jsonl("data/links.jsonl")}
    plan = [p for p in load_jsonl("data/record_plan.jsonl") if p["split"] == "train"]
    records = load_records("data/records_train.jsonl")
    test = load_jsonl("data/test.jsonl")
    test_src = json.loads(Path("data/questions_source.json").read_text(encoding="utf-8"))
    train_q = json.loads(Path("data/train_questions_source.json").read_text(encoding="utf-8"))["linked"]
    generic_gold = test_src["generic_gold"]

    # ---- passages that training must never touch ----
    forbidden = set()
    for l in links.values():
        if l["split"] == "heldout":
            forbidden |= {l["gold_passage_id"], *l["generic_passage_ids"],
                          *generic_gold.get(l["link_id"], [])}
    for it in test:
        if it["type"] == "A" or it.get("link_split") == "heldout":
            forbidden |= set(it["gold_passage_ids"]) | set(it.get("contrast_passage_ids") or [])

    test_questions = {norm(it["question"]) for it in test}
    problems = []
    for lid, qs in train_q.items():
        if links[lid]["split"] != "train":
            problems.append(f"{lid}: training questions written for a held-out link")
        for q in qs:
            if norm(q) in test_questions:
                problems.append(f"{lid}: training question repeats a test question: {q}")
    for lid, l in links.items():
        if l["split"] == "train" and lid not in train_q:
            problems.append(f"{lid}: training link has no training questions")

    rows = []

    # ---- B and C: linked questions on base and twin records ----
    for p in plan:
        lid = p["primary_link"]
        link = links[lid]
        guideline = link["gold_passage_id"]
        generic = generic_gold.get(lid) or link["generic_passage_ids"]
        generic = [g for g in generic if g not in forbidden]
        is_twin = p["twin_of"] is not None
        for w, q in enumerate(train_q.get(lid, []), start=1):
            if is_twin:
                pos, negs, kind = rng.choice(generic), [guideline], "C"
            else:
                pos, negs, kind = guideline, generic[:1], "B"
            rows.append({"ex_id": f"{kind}-{p['patient_id']}-{w}", "kind": kind, "link_id": lid,
                         "question": q, "patient_id": p["patient_id"],
                         "positive_id": pos, "negative_ids": negs})

    # ---- A: heading questions from neighbour pages no rule forbids ----
    link_passages = set()
    for l in links.values():
        link_passages |= {l["gold_passage_id"], *l["generic_passage_ids"]}
    for ids in generic_gold.values():
        link_passages |= set(ids)
    seen_heading, unlinked = set(), []
    for p in corpus:
        if p["layer"] == "hub" or p["passage_id"] in forbidden or p["passage_id"] in link_passages:
            continue
        q = (p.get("heading") or "").split(">")[-1].strip()
        if not q.endswith("?") or norm(q) in seen_heading or norm(q) in test_questions:
            continue
        seen_heading.add(norm(q))
        unlinked.append((q, p["passage_id"]))
    base_ids = [p["patient_id"] for p in plan if p["twin_of"] is None]
    twin_ids = [p["patient_id"] for p in plan if p["twin_of"] is not None]
    for n, (q, pid) in enumerate(unlinked, start=1):
        for j in range(args.records_per_unlinked):
            patient = rng.choice(base_ids if j % 2 == 0 else twin_ids)
            rows.append({"ex_id": f"A-{n:03d}-{j + 1}", "kind": "A", "link_id": "",
                         "question": q, "patient_id": patient,
                         "positive_id": pid, "negative_ids": []})

    # ---- checks ----
    for r in rows:
        for pid in [r["positive_id"], *r["negative_ids"]]:
            if pid not in by_id:
                problems.append(f"{r['ex_id']}: passage {pid} not in corpus")
            if pid in forbidden:
                problems.append(f"{r['ex_id']}: uses a passage reserved for the test set: {pid}")
        if r["patient_id"] not in records:
            problems.append(f"{r['ex_id']}: patient {r['patient_id']} not in training records")
    if problems:
        raise SystemExit("Training set problems:\n  " + "\n  ".join(sorted(set(problems))[:30]))

    out = Path(args.out)
    with out.open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    kinds = Counter(r["kind"] for r in rows)
    print(f"{len(rows)} training examples -> {out}")
    print(f"  B (linked, fact present): {kinds['B']}   C (twin): {kinds['C']}   "
          f"A (unlinked): {kinds['A']} from {len(unlinked)} heading questions")
    print(f"  {len(forbidden)} passages reserved for the test set and never used")


if __name__ == "__main__":
    main()
