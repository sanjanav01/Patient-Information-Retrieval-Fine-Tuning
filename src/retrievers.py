"""Retrievers: BM25 (lexical baseline) and a dense bi-encoder.

Both expose .search(queries, k) -> list of ranked passage_id lists.
"""
import re

import numpy as np


def _tok(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def passage_text(p):
    return f"{p['heading']}. {p['text']}" if p.get("heading") else p["text"]


class BM25Retriever:
    def __init__(self, corpus):
        from rank_bm25 import BM25Okapi
        self.ids = [p["passage_id"] for p in corpus]
        self.bm25 = BM25Okapi([_tok(passage_text(p)) for p in corpus])

    def search(self, queries, k=10):
        out = []
        for q in queries:
            scores = self.bm25.get_scores(_tok(q))
            order = np.argsort(-scores, kind="stable")[:k]
            out.append([self.ids[i] for i in order])
        return out


class DenseRetriever:
    """Bi-encoder retrieval with sentence-transformers. Needs a GPU to be practical.

    model_name can be a Hugging Face id (e.g. 'Qwen/Qwen3-Embedding-0.6B') or a path to a
    fine-tuned checkpoint.
    """

    def __init__(self, corpus, model_name, batch_size=16, device=None):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name, device=device)
        # Always full precision. Some checkpoints load in half precision by default, and the
        # base and fine-tuned models must be scored under the same numerics.
        self.model.float()
        self.batch_size = batch_size
        self.ids = [p["passage_id"] for p in corpus]
        self.doc_emb = self.model.encode(
            [passage_text(p) for p in corpus],
            batch_size=batch_size, normalize_embeddings=True, show_progress_bar=True,
        )
        # Some models (Qwen3 Embedding among them) define a separate prompt for queries.
        prompts = getattr(self.model, "prompts", None) or {}
        self.query_prompt = "query" if "query" in prompts else None

    def search(self, queries, k=10):
        q_emb = self.model.encode(
            list(queries), batch_size=self.batch_size, normalize_embeddings=True,
            prompt_name=self.query_prompt, show_progress_bar=False,
        )
        scores = np.asarray(q_emb) @ np.asarray(self.doc_emb).T
        order = np.argsort(-scores, axis=1, kind="stable")[:, :k]
        return [[self.ids[i] for i in row] for row in order]
