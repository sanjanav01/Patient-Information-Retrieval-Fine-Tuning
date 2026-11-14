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

SYSTEMS = [
    "reproductive", "endocrine_metabolic", "skin_hair", "digestive", "mental_health",
    "sleep", "cardiovascular", "medications", "lifestyle",
]
FACT_TYPES = ["symptom", "diagnosis", "medication", "lab_result", "cycle_log", "history"]


def load_jsonl(path):
    with Path(path).open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def load_records(path):
    """Return {patient_id: record}, checking the schema as it loads."""
    records = {}
    for r in load_jsonl(path):
        for f in r["facts"]:
            if f["system"] not in SYSTEMS:
                raise ValueError(f"{r['patient_id']}/{f['fact_id']}: unknown system {f['system']!r}")
            if f["type"] not in FACT_TYPES:
                raise ValueError(f"{r['patient_id']}/{f['fact_id']}: unknown type {f['type']!r}")
        records[r["patient_id"]] = r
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
        chosen = [f for f in record["facts"] if f["fact_id"] == relevant_fact_id]
        return "\n".join([question, header(record)] + [fact_line(f) for f in chosen])
    raise ValueError(f"unknown condition {condition!r}; choose from {CONDITIONS}")
