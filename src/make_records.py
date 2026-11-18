"""Generate synthetic patient records from the link inventory.

Every record is assembled from slots, so the ground truth is known by construction:
  - a hub fact (the PCOS diagnosis) or, in a twin record, a near-miss fact in its place
  - the extra facts of one primary link (for example 'planning a pregnancy')
  - filler facts from systems unrelated to any link topic

A twin is identical to its base record except that the PCOS diagnosis is replaced by a
near-miss fact. Base and twin form a minimal pair: only the linking fact differs.

Reads   data/links.jsonl, data/fact_bank.json
Writes  data/records.jsonl         test records
        data/records_train.jsonl   training records (different patients, different fillers,
                                   and never the extra facts of a held-out link)
        data/record_plan.jsonl     what each record was built for (used to write questions)

Usage:
    python -m src.make_records                 # seed 13, 200 training base records
    python -m src.make_records --seed 7 --n-train 300
"""
import argparse
import json
import random
from datetime import date, timedelta
from pathlib import Path

from .records import load_jsonl, validate_record

REF_DATE = date(2026, 11, 1)   # "today" for every record; no fact is dated after it


def days_ago(rng, lo, hi):
    return (REF_DATE - timedelta(days=rng.randint(lo, hi))).isoformat()


def stage_and_age(link, rng):
    text = " ".join(f["text"].lower() for f in link["record_facts"])
    if "postmenopausal" in text:
        return "postmenopausal", rng.randint(52, 60)
    if "currently" in text and "pregnant" in text:
        return "pregnant", rng.randint(22, 38)
    return "reproductive", rng.randint(19, 44)


def pick_fillers(pool, rng, lo=6, hi=9):
    """Random fillers covering at least four body systems."""
    for _ in range(50):
        chosen = rng.sample(pool, rng.randint(lo, hi))
        if len({f["system"] for f in chosen}) >= 4:
            return chosen
    return chosen


def summarise(record):
    """Extractive summary: diagnoses and medicines first, then the most recent other facts."""
    facts = record["facts"]
    key = [f for f in facts if f["type"] in ("diagnosis", "medication") or f.get("role") != "filler"]
    rest = sorted((f for f in facts if f not in key), key=lambda f: f["date"], reverse=True)[:3]
    parts = [f["text"] for f in key] + [f["text"] for f in rest]
    return f"{record['age']}-year-old, {record['reproductive_stage']}. " + "; ".join(parts) + "."


def build_pair(pid, link, fillers_pool, near_misses, rng):
    """Return (base record, twin record or None, plan rows)."""
    stage, age = stage_and_age(link, rng)
    slots = []  # (role, fact dict without id)
    hub = next((f for f in link["record_facts"] if f["text"].startswith("Diagnosed with polycystic")), None)
    if hub:
        slots.append(("hub", {**hub, "date": days_ago(rng, 365, min(6 * 365, (age - 16) * 365))}))
    for f in link["record_facts"]:
        if f is not hub:
            slots.append(("extra", {**f, "date": days_ago(rng, 7, 60)}))
    for f in pick_fillers(fillers_pool, rng):
        recent = f["type"] == "symptom"
        slots.append(("filler", {**f, "date": days_ago(rng, 5, 330) if recent else days_ago(rng, 30, 5 * 365)}))
    slots.sort(key=lambda s: s[1]["date"])

    def assemble(patient_id, slot_list):
        facts = [{"fact_id": f"{patient_id}_f{i + 1:02d}", "system": f["system"], "type": f["type"],
                  "text": f["text"], "date": f["date"], "role": role}
                 for i, (role, f) in enumerate(slot_list)]
        rec = {"patient_id": patient_id, "age": age, "reproductive_stage": stage, "facts": facts}
        rec["summary"] = summarise(rec)
        return rec

    base = assemble(pid, slots)
    linking = [f["fact_id"] for f in base["facts"] if f["role"] in ("hub", "extra")]
    plan = [{"patient_id": pid, "primary_link": link["link_id"], "has_hub": bool(hub),
             "twin_of": None, "near_miss_kind": None, "linking_fact_ids": linking}]

    twin = None
    if hub and link["twin"] == "drop_hub":
        nm = rng.choice(near_misses)
        swapped = [("near_miss", {"system": nm["system"], "type": nm["type"], "text": nm["text"],
                                  "date": f["date"]}) if role == "hub" else (role, f)
                   for role, f in slots]
        twin = assemble(pid + "t", swapped)
        plan.append({"patient_id": pid + "t", "primary_link": link["link_id"], "has_hub": False,
                     "twin_of": pid, "near_miss_kind": nm["kind"],
                     "linking_fact_ids": [f["fact_id"] for f in twin["facts"] if f["role"] == "extra"]})
    return base, twin, plan


def strip_roles(record):
    """Roles are bookkeeping for the plan; the retriever must never see them."""
    out = dict(record)
    out["facts"] = [{k: v for k, v in f.items() if k != "role"} for f in record["facts"]]
    return out


def write_jsonl(path, rows):
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--links", default="data/links.jsonl")
    ap.add_argument("--bank", default="data/fact_bank.json")
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--test-per-link", type=int, default=1)
    ap.add_argument("--n-train", type=int, default=200, help="training base records (twins are extra)")
    ap.add_argument("--out-dir", default="data")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    links = load_jsonl(args.links)
    bank = json.loads(Path(args.bank).read_text(encoding="utf-8"))
    fillers = list(bank["fillers"])
    rng.shuffle(fillers)
    cut = round(len(fillers) * 0.3)
    test_fillers, train_fillers = fillers[:cut], fillers[cut:]   # no filler appears in both

    test, train, plan = [], [], []
    n = 0
    for link in links:                       # test: every link, train and held-out alike
        for _ in range(args.test_per_link):
            n += 1
            base, twin, rows = build_pair(f"te{n:03d}", link, test_fillers, bank["near_miss"], rng)
            test += [base] + ([twin] if twin else [])
            plan += [{**r, "split": "test", "link_split": link["split"]} for r in rows]

    train_links = [l for l in links if l["split"] == "train"]   # held-out links never train
    for i in range(args.n_train):
        link = train_links[i % len(train_links)]
        base, twin, rows = build_pair(f"tr{i + 1:04d}", link, train_fillers, bank["near_miss"], rng)
        train += [base] + ([twin] if twin else [])
        plan += [{**r, "split": "train", "link_split": "train"} for r in rows]

    problems = [p for r in test + train for p in validate_record(r, REF_DATE.isoformat())]
    held_extra = {f["text"] for l in links if l["split"] == "heldout" for f in l["record_facts"]
                  if not f["text"].startswith("Diagnosed with polycystic")}
    leaked = {f["text"] for r in train for f in r["facts"]} & held_extra
    if leaked:
        problems.append(f"held-out linking facts appear in training records: {sorted(leaked)}")
    shared = ({f["text"] for r in test for f in r["facts"] if f["role"] == "filler"}
              & {f["text"] for r in train for f in r["facts"] if f["role"] == "filler"})
    if shared:
        problems.append(f"fillers shared between test and train: {sorted(shared)[:3]}")

    out = Path(args.out_dir)
    write_jsonl(out / "records.jsonl", [strip_roles(r) for r in test])
    write_jsonl(out / "records_train.jsonl", [strip_roles(r) for r in train])
    write_jsonl(out / "record_plan.jsonl", plan)

    def count(rows, twins):
        return sum(1 for r in rows if r["patient_id"].endswith("t") == twins)
    print(f"seed {args.seed}")
    print(f"test : {count(test, False)} base + {count(test, True)} twins -> {out / 'records.jsonl'}")
    print(f"train: {count(train, False)} base + {count(train, True)} twins -> {out / 'records_train.jsonl'}")
    nfacts = [len(r["facts"]) for r in test + train]
    print(f"facts per record: min {min(nfacts)}, mean {sum(nfacts) / len(nfacts):.1f}, max {max(nfacts)}")
    print(f"plan -> {out / 'record_plan.jsonl'}")
    if problems:
        raise SystemExit("PROBLEMS:\n  " + "\n  ".join(problems[:20]))
    print("all records passed validation; no held-out facts or shared fillers in training")


if __name__ == "__main__":
    main()
