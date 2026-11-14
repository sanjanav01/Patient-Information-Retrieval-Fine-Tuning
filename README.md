# Does the Patient Record Help or Hurt?

Fine-tuning a retriever for personalized, cross-system women's health questions.
Combined final project for CS388 (track: Supervised Fine-Tuning) and the ML course.

## Layout

```
src/
  chunk_corpus.py   raw pages (data/raw/*.md) -> data/corpus.jsonl
  records.py        patient record schema + the four query renderings
  retrievers.py     BM25 and dense (sentence-transformers) retrievers
  evaluate.py       recall / MRR / nDCG by question type, over-linking rate
notebooks/
  00_setup_colab.ipynb   GPU check, clone or pull the repo, install, smoke test
  01_pilot_eval.ipynb    BM25 + base model on the pilot set
data/
  raw/              one .md file per source page (not committed)
  corpus.jsonl      passages
  records.jsonl     synthetic patient records
  test.jsonl        test items
results/            metric tables (small CSVs are committed)
```

The files in `data/` that ship with this skeleton are PLACEHOLDERS that only prove the
pipeline runs. They are not medical guidance. Replace them with the real corpus, records
and questions.

## Run locally (no GPU needed)

```bash
pip install rank_bm25 pandas numpy
python -m src.chunk_corpus --raw data/raw --out data/corpus.jsonl
python -m src.evaluate --retriever bm25 --out results/pilot_bm25.csv
```

## Run on Colab (GPU)

Open `notebooks/00_setup_colab.ipynb`, pick the Colab kernel, run all cells, then:

```bash
python -m src.evaluate --retriever dense --model Qwen/Qwen3-Embedding-0.6B --out results/pilot_dense.csv
```

## Data formats

`data/raw/*.md`: first lines are `source: ...` and `url: ...`, then the page text with
`#` / `##` headings.

`corpus.jsonl`: `passage_id, source, url, heading, text`

`records.jsonl`: `patient_id, age, reproductive_stage, summary, facts[]` where each fact is
`fact_id, system, type, text, date`

`test.jsonl`: `item_id, type (A|B|C), topic, patient_id, question, gold_passage_id,
relevant_fact_id (type B), lure_passage_id (type C)`

## Conditions

| Name | Query given to the retriever |
|---|---|
| `q` | question only |
| `raw` | question + every record fact in date order |
| `summary` | question + the record's `summary` field |
| `selected` | question + top-3 facts chosen by similarity to the question |
| `oracle` | question + the fact marked relevant (upper bound; type B only adds a fact) |
