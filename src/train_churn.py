import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, classification_report
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression


def _build_features(customers: pd.DataFrame, engage: pd.DataFrame) -> pd.DataFrame:
    agg = engage.groupby("user_id").agg(
        days_active=("day", "nunique"),
        chats=("chat_cnt", "sum"),
        views=("view_cnt", "sum"),
        clicks=("click_cnt", "sum"),
        tasks=("task_done", "sum"),
        avg_daily_views=("view_cnt", "mean"),
    )
    df = customers.merge(agg, left_on="user_id", right_index=True, how="left").fillna(0)

    # synth churn label: low activity and low clicks imply higher churn risk
    score = 0.4 * (1 - df["days_active"] / 30) + 0.3 * (1 - df["clicks"].rank(pct=True)) + 0.3 * (1 - df["views"].rank(pct=True))
    prob = np.clip(score, 0.05, 0.95)
    df["churn_label"] = np.random.binomial(1, prob)
    return df


def train_churn_model(customers_csv: str, engage_csv: str, model_dir: str = "models") -> str:
    os.makedirs(model_dir, exist_ok=True)
    customers = pd.read_csv(customers_csv)
    engage = pd.read_csv(engage_csv)
    df = _build_features(customers, engage)

    feature_cols = [
        "aum",
        "age",
        "days_active",
        "chats",
        "views",
        "clicks",
        "tasks",
        "avg_daily_views",
    ]

    X = df[feature_cols]
    y = df["churn_label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

    pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=300)),
    ])
    pipe.fit(X_train, y_train)

    y_prob = pipe.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, y_prob)
    print(f"Churn AUC: {auc:.3f}")
    print(classification_report(y_test, (y_prob > 0.5).astype(int)))

    path = os.path.join(model_dir, "churn_pipeline.pkl")
    joblib.dump({"model": pipe, "features": feature_cols}, path)
    return path


def score_churn(df_features: pd.DataFrame, model_path: str) -> np.ndarray:
    pack = joblib.load(model_path)
    model = pack["model"]
    features = pack["features"]
    return model.predict_proba(df_features[features])[:, 1]

