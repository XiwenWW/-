import os
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


def train_intent_model(chat_csv: str, model_dir: str = "models") -> str:
    os.makedirs(model_dir, exist_ok=True)
    df = pd.read_csv(chat_csv)
    if df.empty:
        # create a tiny seed dataset if chats are empty
        df = pd.DataFrame({
            "text": [
                "想了解一下今天的市场情况",
                "我想做基金定投，有什么组合推荐",
                "ETF怎么申购",
                "昨天咨询没人回",
                "我比较保守",
            ],
            "intent": ["资讯", "理财", "产品咨询", "抱怨", "风险偏好"],
        })

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["intent"], test_size=0.2, random_state=42, stratify=df["intent"]
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
        ("clf", LogisticRegression(max_iter=200)),
    ])
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    try:
        print(classification_report(y_test, y_pred))
    except Exception:
        pass

    path = os.path.join(model_dir, "intent_pipeline.pkl")
    joblib.dump(pipeline, path)
    return path


def predict_intents(texts, model_path: str):
    model = joblib.load(model_path)
    return model.predict(texts)

