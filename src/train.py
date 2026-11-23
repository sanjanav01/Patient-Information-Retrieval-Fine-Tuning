"""Fine-tune the embedding model for one record format (query condition).

One model is trained per condition, so that each fine-tuned model is compared with the base
model on the same input format it was trained on.

Training example = (query, correct passage, hard negative):
  query          question rendered with the patient record in the chosen format
  correct        data/train.jsonl `positive_id`
  hard negative  data/train.jsonl `negative_ids` (the passage that would be right for the twin
                 patient); where an example has none, a random other passage
Every other passage in the batch also acts as a negative (multiple negatives ranking loss,
gradient-cached so a large batch fits on a small GPU).

Hyperparameters are fixed in advance and were not tuned on the test set.

Usage:
    python -m src.train --condition raw --out models/ft_raw
"""
import argparse
import json
import math
import random
from pathlib import Path

from .records import build_query, load_jsonl, load_records
from .retrievers import passage_text

TRAINABLE = ["q", "raw", "summary", "selected"]


def build_examples(train, records, corpus, condition, selector=None, seed=13):
    """Return a list of {anchor, positive, negative} dicts."""
    rng = random.Random(seed)
    by_id = {p["passage_id"]: p for p in corpus}
    used = {r["positive_id"] for r in train} | {n for r in train for n in r["negative_ids"]}
    # random negatives come only from passages the training set already uses, so nothing
    # reserved for the test set can slip in here
    pool = sorted(used)
    out = []
    for r in train:
        query = build_query(r["question"], records[r["patient_id"]], condition, model=selector)
        if r["negative_ids"]:
            neg = r["negative_ids"][0]
        else:
            neg = rng.choice(pool)
            while neg == r["positive_id"]:
                neg = rng.choice(pool)
        out.append({"anchor": query,
                    "positive": passage_text(by_id[r["positive_id"]]),
                    "negative": passage_text(by_id[neg])})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--condition", choices=TRAINABLE, required=True)
    ap.add_argument("--base-model", default="Qwen/Qwen3-Embedding-0.6B")
    ap.add_argument("--train", default="data/train.jsonl")
    ap.add_argument("--records", default="data/records_train.jsonl")
    ap.add_argument("--corpus", default="data/corpus.jsonl")
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=float, default=3)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--mini-batch-size", type=int, default=4,
                    help="chunk size for the gradient cache; lower it if the GPU runs out of memory")
    ap.add_argument("--max-seq-length", type=int, default=512)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--no-fp16", action="store_true", help="train in full precision")
    ap.add_argument("--limit", type=int, default=0, help="use only the first N examples (dry runs)")
    args = ap.parse_args()

    import torch
    from datasets import Dataset
    from sentence_transformers import (SentenceTransformer, SentenceTransformerTrainer,
                                       SentenceTransformerTrainingArguments)
    from sentence_transformers.losses import CachedMultipleNegativesRankingLoss
    from sentence_transformers.training_args import BatchSamplers

    train = load_jsonl(args.train)
    if args.limit:
        random.Random(args.seed).shuffle(train)
        train = train[:args.limit]
    records = load_records(args.records)
    corpus = load_jsonl(args.corpus)

    model = SentenceTransformer(args.base_model)
    # Full-precision master weights. The checkpoint loads in bfloat16 by default, which (a) breaks
    # mixed-precision training and (b) is too coarse for small learning-rate updates to register.
    model.float()
    if torch.cuda.is_available():
        print(f"GPU {torch.cuda.get_device_name(0)}, "
              f"{torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB; "
              f"weights {next(model.parameters()).dtype}; mini-batch {args.mini_batch_size}; "
              f"mixed precision {'off' if args.no_fp16 else 'fp16'}", flush=True)
    # 'selected' needs a model to pick the facts. The untouched base model does it, before any
    # weight changes, so fact selection is identical for the base and the fine-tuned retriever.
    selector = model if args.condition == "selected" else None
    examples = build_examples(train, records, corpus, args.condition, selector, args.seed)
    dataset = Dataset.from_list(examples)
    print(f"condition={args.condition}  examples={len(dataset)}")
    print("example query:\n" + examples[0]["anchor"][:600])

    original_max_len = model.max_seq_length
    model.max_seq_length = min(args.max_seq_length, original_max_len or args.max_seq_length)
    loss = CachedMultipleNegativesRankingLoss(model, mini_batch_size=args.mini_batch_size)

    query_prompt = (getattr(model, "prompts", None) or {}).get("query")
    targs = SentenceTransformerTrainingArguments(
        output_dir=str(Path(args.out) / "_trainer"),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        learning_rate=args.lr,
        warmup_ratio=0.1,
        fp16=torch.cuda.is_available() and not args.no_fp16,
        disable_tqdm=True,
        batch_sampler=BatchSamplers.NO_DUPLICATES,
        prompts={"anchor": query_prompt} if query_prompt else None,
        logging_steps=10,
        save_strategy="no",
        report_to="none",
        seed=args.seed,
    )
    from transformers import TrainerCallback

    class StopOnBadLoss(TrainerCallback):
        """Stop at the first logged loss that is not a number, instead of at the end."""
        def on_log(self, args_, state, control, logs=None, **kw):
            loss_value = (logs or {}).get("loss")
            if loss_value is not None:
                print(f"step {state.global_step}/{state.max_steps}  loss {loss_value:.4f}", flush=True)
                if not math.isfinite(loss_value):
                    raise SystemExit("training loss is not a number; rerun with --no-fp16")

    trainer = SentenceTransformerTrainer(model=model, args=targs, train_dataset=dataset, loss=loss,
                                         callbacks=[StopOnBadLoss()])
    result = trainer.train()
    if not math.isfinite(result.training_loss):
        raise SystemExit("training loss is not a number; rerun with --no-fp16")

    model.max_seq_length = original_max_len       # evaluate with the same limit as the base model
    model.save(args.out)
    config = {**vars(args), "n_examples": len(dataset), "train_loss": result.training_loss,
              "loss": "CachedMultipleNegativesRankingLoss", "warmup_ratio": 0.1,
              "loss_log": [h for h in trainer.state.log_history if "loss" in h]}
    (Path(args.out) / "train_config.json").write_text(json.dumps(config, indent=1))
    print(f"final training loss {result.training_loss:.4f}; model -> {args.out}")


if __name__ == "__main__":
    main()
