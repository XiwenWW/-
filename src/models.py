from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import classification_report


@dataclass
class Artifacts:
    intent_model_path: str
    churn_model_path: str


def train_intent_model(df: pd.DataFrame, artifacts_dir: str) -> Pipeline:
    X = df["last_text"].fillna("")
    y = df["last_intent"].astype(str)

    model = Pipeline(
        steps=[
            ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ("clf", LogisticRegression(max_iter=1000, n_jobs=None)),
        ]
    )
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, zero_division=0)
    os.makedirs(artifacts_dir, exist_ok=True)
    joblib.dump(model, os.path.join(artifacts_dir, "intent_model.joblib"))

    with open(os.path.join(artifacts_dir, "intent_report.txt"), "w", encoding="utf-8") as f:
        f.write(report)

    return model


def train_churn_model(df: pd.DataFrame, artifacts_dir: str) -> Pipeline:
    feature_cols_num = ["msgs_30d", "sessions_30d", "avg_resp_min", "sentiment", "holdings_cnt"]
    feature_cols_cat = ["aum_group", "last_intent"]

    X = df[feature_cols_num + feature_cols_cat]
    y = df["label_churn"].astype(int)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), feature_cols_num),
            ("cat", OneHotEncoder(handle_unknown="ignore"), feature_cols_cat),
        ]
    )

    model = Pipeline(
        steps=[
            ("prep", preprocessor),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, zero_division=0)
    os.makedirs(artifacts_dir, exist_ok=True)
    joblib.dump(model, os.path.join(artifacts_dir, "churn_model.joblib"))

    with open(os.path.join(artifacts_dir, "churn_report.txt"), "w", encoding="utf-8") as f:
        f.write(report)

    return model


def load_models(artifacts_dir: str) -> Tuple[Pipeline, Pipeline]:
    intent = joblib.load(os.path.join(artifacts_dir, "intent_model.joblib"))
    churn = joblib.load(os.path.join(artifacts_dir, "churn_model.joblib"))
    return intent, churn