from __future__ import annotations
import os
import yaml
import pandas as pd

from .utils import set_random_seed, ensure_dirs
from .synth_data import generate
from .models import train_intent_model, train_churn_model
from .nba import recommend_action


CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config.yml")


def main() -> None:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    seed = int(cfg.get("random_seed", 42))
    n_customers = int(cfg.get("n_customers", 3000))
    dirs = cfg.get("output_dirs", {})
    data_dir = os.path.join(os.path.dirname(CONFIG_PATH), dirs.get("data", "data"))
    art_dir = os.path.join(os.path.dirname(CONFIG_PATH), dirs.get("artifacts", "artifacts"))
    out_dir = os.path.join(os.path.dirname(CONFIG_PATH), dirs.get("outputs", "outputs"))

    set_random_seed(seed)
    ensure_dirs(data_dir, art_dir, out_dir)

    # 1) Data
    df = generate(n_customers=n_customers, seed=seed)
    data_path = os.path.join(data_dir, "synth_t30.csv")
    df.to_csv(data_path, index=False)

    # 2) Intent model
    intent_model = train_intent_model(df, art_dir)

    # 3) Churn model
    churn_model = train_churn_model(df, art_dir)

    # 4) Scoring and NBA
    intent_pred = intent_model.predict(df["last_text"].fillna(""))
    churn_prob = churn_model.predict_proba(
        df[["msgs_30d", "sessions_30d", "avg_resp_min", "sentiment", "holdings_cnt", "aum_group", "last_intent"]]
    )[:, 1]

    scored = df.copy()
    scored["intent_pred"] = intent_pred
    scored["churn_prob"] = churn_prob

    recs = scored.apply(recommend_action, axis=1, result_type="expand")
    scored = pd.concat([scored, recs], axis=1)

    keep_cols = [
        "user_id", "aum_group", "msgs_30d", "avg_resp_min", "holdings_cnt",
        "last_intent", "last_text", "sentiment", "label_churn",
        "intent_pred", "churn_prob", "priority", "action",
    ]
    out_path = os.path.join(out_dir, "scored_actions.csv")
    scored[keep_cols].to_csv(out_path, index=False)

    print(f"Saved data -> {data_path}")
    print(f"Saved scored actions -> {out_path}")


if __name__ == "__main__":
    main()