# Does the Patient Record Help or Hurt?

Fine-tuning a retriever for personalized, cross-system women's health questions.

## Overview

The right answer to a health question often depends on the patient's history, but which
parts of that history matter, if any, differs from person to person and question to
question. This project studies how a patient's record should be represented at the
retrieval step of a health chatbot: whether attaching the record helps or misleads the
retriever, how the form of the record changes the outcome, and whether fine-tuning the
retriever removes the harm.

The test case is polycystic ovary syndrome (PCOS), whose guideline links reproductive
health to sleep, mood, metabolism and the heart.

## Method

- **Task:** passage retrieval given a patient question and a representation of her record
- **Corpus:** 615 passages. 72 from the 2023 international PCOS guideline (Teede et al.,
  CC BY-NC 4.0) and 543 from the Office on Women's Health (public domain)
- **Links:** 29 cross-system links between a record fact and a guideline passage,
  21 used for training and 8 held out
- **Records:** synthetic. Each patient has a twin whose record is identical except that
  the PCOS diagnosis is replaced by a near-miss fact such as "sister has PCOS"
- **Test set:** 204 items of four kinds

| Type | Record | Correct passage | Items |
|---|---|---|---|
| B linked | has the linking fact | guideline | 87 |
| C twin | near-miss fact instead | generic | 45 |
| A unlinked | any | generic | 48 |
| N named | question names PCOS | guideline and generic | 24 |

- **Record formats (query conditions):**

| Name | Query given to the retriever |
|---|---|
| `q` | question only |
| `raw` | question + every record fact in date order |
| `summary` | question + a short summary of the record |
| `selected` | question + top-3 facts by similarity to the question |
| `oracle` | question + the linking facts (upper bound) |

- **Models:** BM25 baseline and Qwen3-Embedding-0.6B, before and after fine-tuning
- **Fine-tuning:** 1,784 examples, cached multiple negatives ranking loss, 3 epochs,
  learning rate 2e-5, batch size 32, one model per record format, seeds 13, 21, 34
- **Metrics:** recall@1, recall@5, and how often the correct passage outranks the
  contrasting one

## Results

Recall@5, base model to fine-tuned model (mean of three seeds), same record format.

| Item type | Raw record | Summary |
|---|---|---|
| B linked | 0.74 to 0.90 | 0.82 to 0.93 |
| C twin | 0.56 to 0.94 | 0.49 to 0.96 |
| A unlinked | 0.98 to 0.91 | 0.92 to 0.92 |

- Attaching the record helped the base model on linked questions (0.32 with the question
  only, 0.74 with the raw record) but misled it on twins, where the guideline passage
  outranked the correct generic passage in up to 64% of cases
- Fine-tuning removed that over-linking: the correct passage was preferred in 98 to 100%
  of twin cases
- Recall on links seen in training reached 1.00. Recall on the 8 held-out links did not
  improve, so the model learned when a record calls for the guideline but not which
  passage answers an unseen link
- Side effects: lower recall on some unlinked questions (seed dependent) and fewer
  generic passages returned for questions that name PCOS

## Repository

```
src/
  fetch_corpus.py     download the guideline and womenshealth.gov pages into data/raw/
  chunk_corpus.py     raw pages -> passages
  links.py            build and check the link inventory
  records.py          record schema, validation, query renderings
  make_records.py     synthetic records and near-miss twins
  make_test.py        assemble the test set
  make_train.py       assemble the fine-tuning set
  retrievers.py       BM25 and dense retrievers
  evaluate.py         metrics by condition, item type and link split
  train.py            fine-tune the embedding model for one record format
  rescore.py          recompute scores with completed labels
  make_figures.py     figures 1-3 (baseline)
  make_figures_ft.py  figures 4-6 (fine-tuning)
notebooks/
  00_setup_colab.ipynb         GPU check, clone, install, smoke test
  01_pilot_eval.ipynb          BM25 and the base model on the test set
  03_finetune_resumable.ipynb  base evaluation and fine-tuning, seed 13
  04_more_seeds.ipynb          seeds 21 and 34 for the raw and summary formats
data/      link inventory, records, questions, test and training sets, label judgments
results/   evaluation summaries and per-item ranks
figures/   paper figures (png and pdf)
```

## Reproduce

```bash
pip install -r requirements.txt
python -m src.fetch_corpus      # needs network
python -m src.chunk_corpus
python -m src.links
python -m src.make_records
python -m src.make_test
python -m src.make_train
python -m src.evaluate --retriever bm25 --out results/pilot_bm25.csv
python -m src.evaluate --retriever dense --model Qwen/Qwen3-Embedding-0.6B --out results/base.csv
python -m src.train --condition raw --out models/ft_raw        # GPU
python -m src.evaluate --retriever dense --model models/ft_raw \
    --select-model Qwen/Qwen3-Embedding-0.6B --out results/ft_raw.csv
python -m src.rescore           # completed labels -> results/rescored*.csv
python -m src.make_figures      # figures 1-3
python -m src.make_figures_ft   # figures 4-6
```

Fine-tuning was run on a 16 GB T4 GPU through the notebooks. Source pages and model
checkpoints are not stored in the repository.

## Data and licences

- Teede et al. (2023), Recommendations from the 2023 International Evidence-based
  Guideline for the Assessment and Management of Polycystic Ovary Syndrome,
  Human Reproduction 38(9). CC BY-NC 4.0
- Office on Women's Health, womenshealth.gov. US federal public domain
- Patient records are synthetic. No real patient data is used
