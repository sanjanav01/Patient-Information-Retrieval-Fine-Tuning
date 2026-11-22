"""Patient records and the query renderings (the experimental conditions).

A record is a dict:
    patient_id, age, reproductive_stage, summary, facts[]
A fact is a dict:
    fact_id, system, type, text, date (YYYY-MM-DD)
"""
import json
import re
from pathlib import Path

CONDITIONS = ["q", "raw", "summary", "selected", "oracle"]

# Body-system tags. Cross-system links are defined on ICD-10 blocks (see data/links_source.json);
# these coarser tags are what the 'selected' rendering shows the retriever.
SYSTEMS = [
    "reproductive", "endocrine_metabolic", "skin_hair", "digestive", "mental_health",
    "sleep", "cardiovascular", "medications", "lifestyle", "respiratory", "musculoskeletal",
    "preventive", "eyes_ears_dental", "urinary", "neurological", "infection",
]
FACT_TYPES = ["symptom", "diagnosis", "medication", "lab_result", "cycle_log", "history"]

# The schema is a simplification of HL7 FHIR: each fact type corresponds to one resource.
FHIR_RESOURCE = {
    "diagnosis": "Condition",
    "symptom": "Observation",
    "lab_result": "Observation",
    "cycle_log": "Observation",
    "medication": "MedicationStatement",
    "history": "Observation",          # social / past history
}
STAGES = ["reproductive", "pregnant", "perimenopausal", "postmenopausal"]


def validate_record(r, ref_date="2026-11-01"):
    """Return a list of problems with one record (empty if it is well formed)."""
    out, pid = [], r.get("patient_id", "?")
    if r.get("reproductive_stage") not in STAGES:
        out.append(f"{pid}: unknown reproductive_stage {r.get('reproductive_stage')!r}")
    if not 15 <= r.get("age", 0) <= 90:
        out.append(f"{pid}: implausible age {r.get('age')}")
    seen_ids, seen_text = set(), set()
    for f in r.get("facts", []):
        fid = f.get("fact_id", "?")
        if f.get("system") not in SYSTEMS:
            out.append(f"{pid}/{fid}: unknown system {f.get('system')!r}")
        if f.get("type") not in FACT_TYPES:
            out.append(f"{pid}/{fid}: unknown type {f.get('type')!r}")
        d = f.get("date", "")
        if len(d) != 10 or d > ref_date:
            out.append(f"{pid}/{fid}: date {d!r} missing or after {ref_date}")
        elif int(d[:4]) < int(ref_date[:4]) - r.get("age", 0):
            out.append(f"{pid}/{fid}: date {d} is before the patient was born")
        if fid in seen_ids:
            out.append(f"{pid}: duplicate fact_id {fid}")
        if f.get("text") in seen_text:
            out.append(f"{pid}: duplicate fact text {f.get('text')!r}")
        seen_ids.add(fid); seen_text.add(f.get("text"))
    text = " ".join(f.get("text", "").lower() for f in r.get("facts", []))
    stage = r.get("reproductive_stage")
    if stage == "postmenopausal" and ("pregnan" in text or r.get("age", 0) < 45):
        out.append(f"{pid}: postmenopausal record is under 45 or mentions pregnancy")
    if stage == "pregnant" and "planning to try for a pregnancy" in text:
        out.append(f"{pid}: pregnant record also says a pregnancy is being planned")
    if "currently" in text and "pregnant" in text and stage != "pregnant":
        out.append(f"{pid}: mentions a current pregnancy but stage is {stage}")
    return out


def load_jsonl(path):
    with Path(path).open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_records(path):
    """Return {patient_id: record}, checking the schema as it loads."""
    records, problems = {}, []
    for r in load_jsonl(path):
        problems += validate_record(r)
        records[r["patient_id"]] = r
    if problems:
        raise ValueError("Record problems:\n  " + "\n  ".join(problems[:20]))
    return records


def header(record):
    return f"Patient: age {record['age']}, {record['reproductive_stage']}."


def fact_line(fact):
    return f"{fact['system']} | {fact['date']} | {fact['text']}"


def _tokens(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def lexical_scores(question, facts):
    """Word-overlap score for each fact. Stand-in when no embedding model is passed."""
    q = _tokens(question)
    return [len(q & _tokens(f["text"])) / (len(_tokens(f["text"])) or 1) for f in facts]


def select_facts(question, record, k=3, model=None):
    """Top-k facts by similarity to the question.

    model: a SentenceTransformer (or anything with .encode). If None, uses word overlap.
    """
    facts = record["facts"]
    if not facts:
        return []
    if model is None:
        scores = lexical_scores(question, facts)
    else:
        import numpy as np
        emb = model.encode([question] + [f["text"] for f in facts], normalize_embeddings=True)
        scores = (np.asarray(emb[1:]) @ np.asarray(emb[0])).tolist()
    order = sorted(range(len(facts)), key=lambda i: -scores[i])[:k]
    return [facts[i] for i in order]


def build_query(question, record, condition, k=3, model=None, relevant_fact_id=None):
    """Render the text given to the retriever for one test item under one condition."""
    if condition == "q":
        return question
    if condition == "raw":
        facts = sorted(record["facts"], key=lambda f: f["date"])
        return "\n".join([question, header(record)] + [fact_line(f) for f in facts])
    if condition == "summary":
        return f"{question}\n{header(record)} {record.get('summary', '')}".strip()
    if condition == "selected":
        chosen = select_facts(question, record, k=k, model=model)
        return "\n".join([question, header(record)] + [fact_line(f) for f in chosen])
    if condition == "oracle":
        wanted = [relevant_fact_id] if isinstance(relevant_fact_id, str) else list(relevant_fact_id or [])
        chosen = [f for f in record["facts"] if f["fact_id"] in wanted]
        return "\n".join([question, header(record)] + [fact_line(f) for f in chosen])
    raise ValueError(f"unknown condition {condition!r}; choose from {CONDITIONS}")
