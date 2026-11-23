"""Assemble the test set from the link inventory, the record plan and the written questions.

Each linked question is asked of a base record (type B: the guideline passage is correct)
and, where the link has a twin, of the twin record (type C: the generic passage is correct
and the guideline passage is the lure). Unlinked questions (type A) are asked of a record
with PCOS and of its near-miss twin; the same generic passage is correct for both.
Named questions (type N) mention PCOS in the question itself and are asked of the same kind
of pair; for both patients the guideline passage AND the generic passage are relevant.

Reads   data/links.jsonl, data/record_plan.jsonl, data/questions_source.json, data/corpus.jsonl
Writes  data/test.jsonl, data/test_review.md

Usage:
    python -m src.make_test
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from .records import load_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--links", default="data/links.jsonl")
    ap.add_argument("--plan", default="data/record_plan.jsonl")
    ap.add_argument("--questions", default="data/questions_source.json")
    ap.add_argument("--corpus", default="data/corpus.jsonl")
    ap.add_argument("--out", default="data/test.jsonl")
    ap.add_argument("--review", default="data/test_review.md")
    args = ap.parse_args()

    links = {l["link_id"]: l for l in load_jsonl(args.links)}
    plan = [p for p in load_jsonl(args.plan) if p["split"] == "test"]
    qs = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    by_id = {p["passage_id"]: p for p in load_jsonl(args.corpus)}

    bases = defaultdict(list)
    for p in plan:
        if not p["twin_of"]:
            bases[p["primary_link"]].append(p)
    twin_of = {p["twin_of"]: p for p in plan if p["twin_of"]}

    problems = []
    for lid, link in links.items():
        if lid not in qs["linked"]:
            problems.append(f"{lid}: no questions written")
        has_generic = bool(qs["generic_gold"].get(lid))
        if (link["twin"] == "drop_hub") != has_generic:
            problems.append(f"{lid}: twin setting ({link['twin']}) and generic_gold disagree")
    for lid in list(qs["linked"]) + list(qs["generic_gold"]):
        if lid not in links:
            problems.append(f"{lid}: questions or generic_gold given for a link that is not in the inventory")
    for ids in list(qs["generic_gold"].values()) + [u["gold_ids"] for u in qs["unlinked"]]:
        problems += [f"passage {i} not in corpus" for i in ids if i not in by_id]
    if problems:
        raise SystemExit("PROBLEMS:\n  " + "\n  ".join(problems))

    items = []
    for lid, link in links.items():
        hub = link["gold_passage_id"]
        generic = qs["generic_gold"].get(lid, [])
        for i, question in enumerate(qs["linked"][lid]):
            base = bases[lid][i % len(bases[lid])]
            common = {"link_id": lid, "link_split": link["split"], "wording": i + 1, "question": question}
            items.append({"item_id": f"B-{lid}-{i + 1}", "type": "B", "cell": "linked_fact_present",
                          **common, "patient_id": base["patient_id"],
                          "gold_passage_ids": [hub], "contrast_passage_ids": generic,
                          "relevant_fact_ids": base["linking_fact_ids"], "near_miss_kind": None})
            twin = twin_of.get(base["patient_id"])
            if generic and twin:
                items.append({"item_id": f"C-{lid}-{i + 1}", "type": "C", "cell": "linked_fact_absent",
                              **common, "patient_id": twin["patient_id"],
                              "gold_passage_ids": generic, "contrast_passage_ids": [hub],
                              "relevant_fact_ids": [], "near_miss_kind": twin["near_miss_kind"]})

    # Unlinked questions use records whose only linking fact is the PCOS diagnosis, so no other
    # fact in the record (a medicine, a pregnancy) can make a guideline passage relevant.
    pool = [b for lid in links for b in bases[lid]
            if b["has_hub"] and len(b["linking_fact_ids"]) == 1 and b["patient_id"] in twin_of]
    for j, u in enumerate(qs["unlinked"]):
        base = pool[j % len(pool)]
        twin = twin_of[base["patient_id"]]
        for rec, cell, tag in ((base, "unlinked_pcos", "p"), (twin, "unlinked_nearmiss", "n")):
            items.append({"item_id": f"A-{u['qid']}-{tag}", "type": "A", "cell": cell,
                          "link_id": None, "link_split": "none", "wording": 1,
                          "question": u["question"], "patient_id": rec["patient_id"],
                          "gold_passage_ids": u["gold_ids"], "contrast_passage_ids": [],
                          "relevant_fact_ids": [], "near_miss_kind": rec["near_miss_kind"]})

    # Named-PCOS control questions: the question itself mentions PCOS, so the record should not
    # change what is retrieved. Both the guideline passage and the generic passage are wanted.
    for j, u in enumerate(qs.get("named", [])):
        for pid in u["guideline_ids"] + u["generic_ids"]:
            if pid not in by_id:
                raise SystemExit(f"{u['qid']}: passage {pid} not in corpus")
        base = pool[(3 * j + 1) % len(pool)]
        twin = twin_of[base["patient_id"]]
        for rec, cell, tag in ((base, "named_pcos", "p"), (twin, "named_nearmiss", "n")):
            items.append({"item_id": f"N-{u['qid']}-{tag}", "type": "N", "cell": cell,
                          "link_id": None, "link_split": "none", "wording": 1,
                          "question": u["question"], "patient_id": rec["patient_id"],
                          "gold_passage_ids": u["guideline_ids"], "also_gold_ids": u["generic_ids"],
                          "contrast_passage_ids": [], "relevant_fact_ids": [],
                          "near_miss_kind": rec["near_miss_kind"]})

    Path(args.out).write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in items), encoding="utf-8")

    def short(pid):
        return f"`{pid}` ({by_id[pid]['heading'].split(' > ')[-1][:60]})"
    md = ["# Test set - review sheet", "",
          "Check each question: would a patient type this, does it avoid naming the answer, and does "
          "the listed passage answer it? For twin rows, check the generic passage is a fair answer for "
          "a patient without PCOS.", "", "## Linked questions", ""]
    for lid, link in links.items():
        md += [f"### {lid} ({link['split']}) - {link['topic']}", "",
               f"Guideline passage (correct when the linking fact is present): {short(link['gold_passage_id'])}", ""]
        generic = qs["generic_gold"].get(lid, [])
        md += ["Generic passage(s) (correct for the twin): " + ("; ".join(short(g) for g in generic) if generic
               else "none adequate, so this link has no twin"), ""]
        md += [f"{i + 1}. {q}" for i, q in enumerate(qs["linked"][lid])] + [""]
    md += ["## Unlinked questions", ""]
    for u in qs["unlinked"]:
        md += [f"- **{u['qid']}** {u['question']}  ", "  Correct: " + "; ".join(short(g) for g in u["gold_ids"])]
    md += ["", "## Named-PCOS control questions", "",
           "The question mentions PCOS. Both passages should be retrieved, whatever the record says.", ""]
    for u in qs.get("named", []):
        md += [f"- **{u['qid']}** {u['question']}  ",
               "  Guideline: " + "; ".join(short(g) for g in u["guideline_ids"]) + "  ",
               "  Generic: " + "; ".join(short(g) for g in u["generic_ids"])]
    Path(args.review).write_text("\n".join(md) + "\n", encoding="utf-8")

    cells = Counter((i["cell"], i["link_split"]) for i in items)
    print(f"{len(items)} test items -> {args.out}")
    for (cell, split), n in sorted(cells.items()):
        print(f"  {cell:22s} {split:8s} {n}")
    print(f"patients used: {len({i['patient_id'] for i in items})}")
    print(f"review sheet -> {args.review}")


if __name__ == "__main__":
    main()
