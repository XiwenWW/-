from __future__ import annotations

import argparse
import os
from datetime import datetime

import numpy as np
import pandas as pd

from wecom_t30.data_gen import SyntheticConfig, generate_synthetic_dataset
from wecom_t30.nlp_model import train_intent_classifier, IntentClassifierPipeline
from wecom_t30.analytics import summarize_t30, build_recommendations


def load_latest_message_per_customer(messages: pd.DataFrame) -> pd.DataFrame:
    messages["ts"] = pd.to_datetime(messages["ts"])  # ensure datetime
    idx = messages.sort_values("ts").groupby("customer_id").tail(1).index
    latest = messages.loc[idx, ["customer_id", "ts", "text"]].copy()
    return latest


def run_pipeline(base_dir: str = ".") -> None:
    # 1) Generate synthetic data
    cfg = SyntheticConfig()
    ds = generate_synthetic_dataset(cfg, base_dir=base_dir)
    customers, messages = ds["customers"], ds["messages"]

    # 2) Train intent classifier
    model_path = os.path.join(base_dir, "models", "intent_pipeline.pkl")
    result = train_intent_classifier(messages, model_path=model_path)

    # 3) Predict intents for latest customer message
    latest = load_latest_message_per_customer(messages)
    pipeline = IntentClassifierPipeline.load(model_path)
    probas = pipeline.predict_proba(latest["text"].astype(str).tolist())
    indices = probas.argmax(axis=1)
    confidences = probas[np.arange(len(indices)), indices]
    labels = pipeline.labels_ or []
    latest["predicted_intent_idx"] = indices
    latest["confidence"] = confidences
    latest["predicted_intent"] = [labels[i] for i in indices]

    # 4) Analytics and Next Best Actions
    latest = latest.merge(customers[["customer_id", "segment", "aum_rmb"]], on="customer_id", how="left")
    out_dir = os.path.join(base_dir, "reports", datetime.utcnow().strftime("%Y%m%d_%H%M%S"))
    os.makedirs(out_dir, exist_ok=True)

    paths = summarize_t30(customers, latest, out_dir)
    nba_path = build_recommendations(customers, latest, out_dir)

    # 5) Save predictions
    latest.to_csv(os.path.join(out_dir, "latest_predictions.csv"), index=False)

    print("Data:", os.path.join(base_dir, "data"))
    print("Model:", model_path)
    print("Reports:", out_dir)
    print("Summary:", paths["summary_path"]) 
    print("NBA:", nba_path)
    print("Done.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="WeCom T+30 Customer NLP + Analytics Demo")
    parser.add_argument("--base_dir", default=".", help="Base directory to write data/models/reports")
    args = parser.parse_args()
    run_pipeline(base_dir=args.base_dir)