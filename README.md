# Does the Patient Record Help or Hurt?

Fine-tuning a retriever for personalized, cross-system women's health questions.
Combined final project for CS388 (track: Supervised Fine-Tuning) and the ML course.

## Idea

A patient asks a question. The right evidence sometimes depends on a fact in her record from
another body system (she has PCOS and asks about snoring), and sometimes does not. The
project tests whether a retriever reads the record, instead of assuming every question is
about PCOS or assuming the generic passage is always right.

Test items sit on a two-by-two grid:

|                        | Topic has a guideline link        | Topic has no link     |
|------------------------|-----------------------------------|-----------------------|
| Linking fact present   | B: guideline passage is correct   | A: generic is correct |
| Linking fact absent    | C: generic is correct (twin)      | A: generic is correct |

## Pipeline

```bash
python -m src.fetch_corpus     # download sources -> data/raw/        (needs open network)
python -m src.chunk_corpus     # data/raw/ -> data/corpus.jsonl
python -m src.links            # data/links_source.json -> data/links.jsonl + review sheet
python -m src.make_records     # links + fact bank -> records, training records, record plan
python -m src.make_test        # links + plan + questions -> data/test.jsonl + review sheet
python -m src.evaluate --retriever bm25 --out results/pilot_bm25.csv
python -m src.evaluate --retriever dense --model Qwen/Qwen3-Embedding-0.6B --out results/pilot_dense.csv
python -m src.make_train       # training links + training records + training questions -> data/train.jsonl
python -m src.train --condition raw --out models/ft_raw     # fine-tune for one record format (GPU)
python -m src.evaluate --retriever dense --model models/ft_raw --select-model Qwen/Qwen3-Embedding-0.6B --out results/ft_raw.csv
python -m src.make_figures     # results -> figures/
```

Everything after `fetch_corpus` is deterministic (fixed seed 13).

## Files

```
src/
  fetch_corpus.py   PCOS guideline (Europe PMC) + Office on Women's Health pages -> data/raw/
  chunk_corpus.py   raw pages -> passages
  links.py          builds and checks the link inventory (the answer key)
  records.py        record schema (FHIR-style), validator, the query renderings
  make_records.py   synthetic records: base records and minimal-pair twins
  make_test.py      assembles the test set
  retrievers.py     BM25 and dense (sentence-transformers) retrievers
  evaluate.py       metrics by condition, type, grid cell and link split
  make_train.py     assembles the fine-tuning set (no held-out links, no test passages)
  train.py          fine-tunes the embedding model for one record format
  make_figures.py   paper figures from results/
data/
  links_source.json      HAND-WRITTEN: cross-system links with guideline recommendation numbers
  questions_source.json  HAND-WRITTEN: test questions and vetted generic passages
  fact_bank.json         HAND-WRITTEN: filler facts and near-miss facts
  corpus.jsonl, links.jsonl, records*.jsonl, record_plan.jsonl, test.jsonl   generated
  links_review.md, test_review.md                                           review sheets
notebooks/
  00_setup_colab.ipynb   GPU check, clone or pull, install, smoke test
  01_pilot_eval.ipynb    BM25 and the base model on the test set
```

## Sources and licences

- Hub: Teede et al. (2023), Recommendations from the 2023 International Evidence-based
  Guideline for the Assessment and Management of PCOS, Human Reproduction 38(9). CC BY-NC 4.0.
- Neighbours: Office on Women's Health (womenshealth.gov), US federal public domain.
- Patient records are synthetic. No real patient data is used.

## Query conditions

| Name | Query given to the retriever |
|---|---|
| `q` | question only |
| `raw` | question + every record fact in date order |
| `summary` | question + a template summary of the record |
| `selected` | question + top-3 facts chosen by similarity to the question |
| `oracle` | question + the linking facts (upper bound) |
