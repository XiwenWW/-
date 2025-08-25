from __future__ import annotations

import os
import pickle
from dataclasses import dataclass
from typing import Dict, List, Tuple

import jieba
import numpy as np
import pandas as pd


def tokenize_zh(text: str) -> List[str]:
    text = (text or "").strip().lower()
    if not text:
        return []
    return [tok for tok in jieba.lcut(text) if tok and not tok.isspace()]


class JiebaVectorizer:
    def __init__(self, max_features: int = 5000):
        self.max_features = max_features
        self.vocab_: Dict[str, int] | None = None
        self.idx_to_token_: List[str] | None = None

    def fit(self, texts: List[str]) -> "JiebaVectorizer":
        freq: Dict[str, int] = {}
        for t in texts:
            for tok in tokenize_zh(t):
                freq[tok] = freq.get(tok, 0) + 1
        # Keep most frequent tokens
        sorted_tokens = sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[: self.max_features]
        self.idx_to_token_ = [tok for tok, _ in sorted_tokens]
        self.vocab_ = {tok: i for i, tok in enumerate(self.idx_to_token_)}
        return self

    def transform(self, texts: List[str]) -> List[List[int]]:
        assert self.vocab_ is not None
        docs: List[List[int]] = []
        for t in texts:
            tok_ids: Dict[int, int] = {}
            for tok in tokenize_zh(t):
                if tok in self.vocab_:
                    idx = self.vocab_[tok]
                    tok_ids[idx] = tok_ids.get(idx, 0) + 1
            # Expand to repeated indices for NB scoring convenience
            expanded: List[int] = []
            for idx, cnt in tok_ids.items():
                expanded.extend([idx] * cnt)
            docs.append(expanded)
        return docs

    def fit_transform(self, texts: List[str]) -> List[List[int]]:
        return self.fit(texts).transform(texts)


class MultinomialNB:
    def __init__(self, alpha: float = 1.0):
        self.alpha = alpha
        self.class_log_prior_: np.ndarray | None = None
        self.feature_log_prob_: np.ndarray | None = None
        self.classes_: np.ndarray | None = None

    def fit(self, docs: List[List[int]], y: np.ndarray, vocab_size: int) -> "MultinomialNB":
        classes = np.unique(y)
        self.classes_ = classes
        n_classes = classes.shape[0]
        # Token counts per class
        token_counts = np.zeros((n_classes, vocab_size), dtype=np.float64)
        class_counts = np.zeros(n_classes, dtype=np.float64)

        for doc, label in zip(docs, y):
            c = int(np.where(classes == label)[0][0])
            class_counts[c] += 1
            for tok_idx in doc:
                token_counts[c, tok_idx] += 1.0

        # Priors
        self.class_log_prior_ = np.log((class_counts + self.alpha) / (class_counts.sum() + n_classes * self.alpha))
        # Likelihoods with Laplace smoothing
        smoothed = token_counts + self.alpha
        norm = smoothed.sum(axis=1, keepdims=True)
        self.feature_log_prob_ = np.log(smoothed / norm)
        return self

    def predict_log_proba(self, docs: List[List[int]]) -> np.ndarray:
        assert self.class_log_prior_ is not None and self.feature_log_prob_ is not None
        n_classes = self.class_log_prior_.shape[0]
        log_probas = np.zeros((len(docs), n_classes), dtype=np.float64)
        for i, doc in enumerate(docs):
            # Sum log likelihoods for tokens
            token_ll = self.feature_log_prob_[:, doc].sum(axis=1) if len(doc) else 0.0
            log_probas[i, :] = self.class_log_prior_ + token_ll
        # Stabilize and normalize
        max_log = log_probas.max(axis=1, keepdims=True)
        probs = np.exp(log_probas - max_log)
        probs = probs / probs.sum(axis=1, keepdims=True)
        return np.log(probs)

    def predict_proba(self, docs: List[List[int]]) -> np.ndarray:
        return np.exp(self.predict_log_proba(docs))

    def predict(self, docs: List[List[int]]) -> np.ndarray:
        probas = self.predict_proba(docs)
        return probas.argmax(axis=1)


@dataclass
class TrainingResult:
    labels: List[str]
    vectorizer: JiebaVectorizer
    nb: MultinomialNB
    metrics: Dict[str, float]


class IntentClassifierPipeline:
    def __init__(self, max_features: int = 5000):
        self.vectorizer = JiebaVectorizer(max_features=max_features)
        self.nb = MultinomialNB(alpha=1.0)
        self.labels_: List[str] | None = None
        self.label_to_idx_: Dict[str, int] | None = None

    def fit(self, texts: List[str], labels: List[str]) -> TrainingResult:
        self.labels_ = sorted(list(set(labels)))
        self.label_to_idx_ = {l: i for i, l in enumerate(self.labels_)}
        y = np.array([self.label_to_idx_[l] for l in labels], dtype=int)
        docs = self.vectorizer.fit_transform(texts)
        self.nb.fit(docs, y, vocab_size=len(self.vectorizer.vocab_ or {}))
        # Quick train accuracy for sanity
        pred = self.nb.predict(docs)
        acc = float((pred == y).mean()) if len(y) else 0.0
        return TrainingResult(labels=self.labels_, vectorizer=self.vectorizer, nb=self.nb, metrics={"train_acc": acc})

    def predict_proba(self, texts: List[str]) -> np.ndarray:
        docs = self.vectorizer.transform(texts)
        return self.nb.predict_proba(docs)

    def predict(self, texts: List[str]) -> np.ndarray:
        probs = self.predict_proba(texts)
        return probs.argmax(axis=1)

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump({
                "labels": self.labels_,
                "vectorizer": self.vectorizer,
                "nb": self.nb,
            }, f)

    @staticmethod
    def load(path: str) -> "IntentClassifierPipeline":
        with open(path, "rb") as f:
            state = pickle.load(f)
        pipe = IntentClassifierPipeline()
        pipe.labels_ = state["labels"]
        pipe.vectorizer = state["vectorizer"]
        pipe.nb = state["nb"]
        pipe.label_to_idx_ = {l: i for i, l in enumerate(pipe.labels_ or [])}
        return pipe


def train_intent_classifier(messages_df: pd.DataFrame, model_path: str = "models/intent_pipeline.pkl") -> TrainingResult:
    df = messages_df.dropna(subset=["text", "intent_label"]).copy()
    texts = df["text"].astype(str).tolist()
    labels = df["intent_label"].astype(str).tolist()
    pipeline = IntentClassifierPipeline(max_features=8000)
    result = pipeline.fit(texts, labels)
    pipeline.save(model_path)
    return result


def predict_intents(model_path: str, texts: List[str]) -> Tuple[np.ndarray, np.ndarray, List[str]]:
    pipeline = IntentClassifierPipeline.load(model_path)
    probas = pipeline.predict_proba(texts)
    indices = probas.argmax(axis=1)
    confidences = probas[np.arange(len(texts)), indices]
    return indices, confidences, pipeline.labels_ or []