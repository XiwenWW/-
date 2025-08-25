import os
import joblib
import pandas as pd
from jinja2 import Template
from src.train_intent import predict_intents
from src.train_churn import score_churn


TEMPLATES = {
    "1k": Template("您好{{name}}，为您准备了入门稳健策略包，7天可赎回，欢迎了解～"),
    "5w": Template("{{name}}，基于您近况，推荐‘固收+ 与指数定投’的组合方案，有空我为您讲解一下？"),
    "20w": Template("尊敬的{{name}}，为您定制了‘中低波动增强 + 现金管理’方案，并附上策略周报供参考。")
}


def _summarize_last_intent(chat_df: pd.DataFrame) -> pd.Series:
    last = chat_df.groupby("user_id").tail(1).set_index("user_id")
    return last["intent"] if "intent" in last.columns else last["pred_intent"]


def build_recommendations(
    customer_csv: str,
    engage_csv: str,
    intent_model_path: str,
    churn_model_path: str,
    output_csv: str = "outputs/recommendations.csv",
):
    customers = pd.read_csv(customer_csv)
    engage = pd.read_csv(engage_csv)

    # predict churn
    # build features in the same way as model was trained
    agg = engage.groupby("user_id").agg(
        days_active=("day", "nunique"),
        chats=("chat_cnt", "sum"),
        views=("view_cnt", "sum"),
        clicks=("click_cnt", "sum"),
        tasks=("task_done", "sum"),
        avg_daily_views=("view_cnt", "mean"),
    )
    feat_df = customers.merge(agg, left_on="user_id", right_index=True, how="left").fillna(0)
    churn_prob = score_churn(feat_df, churn_model_path)
    feat_df["churn_prob"] = churn_prob

    # intent summarization using model
    # join last 10 chats if exist to get a flavor of intent
    chat_path = os.path.join(os.path.dirname(customer_csv), "chat_logs.csv")
    chats = pd.read_csv(chat_path)
    if "intent" not in chats.columns:
        chats["pred_intent"] = predict_intents(chats["text"].tolist(), intent_model_path)
    last_intent = _summarize_last_intent(chats)

    df = feat_df.merge(last_intent.rename("last_intent"), left_on="user_id", right_index=True, how="left")

    # NBA rules blending churn and intent and AUM band
    def action(row):
        if row["churn_prob"] > 0.6:
            return "关怀回访 + 响应体验问题 + 发送快速问卷"
        if row["last_intent"] == "理财":
            return "约投顾电话讲解定投/固收+方案"
        if row["last_intent"] == "资讯":
            return "推送研究周报与日内提醒"
        if row["last_intent"] == "产品咨询":
            return "发送流程与费用说明 + 一键开户链接"
        return "常规关怀 + 客户画像完善"

    df["nba_action"] = df.apply(action, axis=1)

    # personalized message by band
    def msg(row):
        name = row.get("user_id", "客户")
        tpl = TEMPLATES.get(row["band"], TEMPLATES["5w"])
        return tpl.render(name=name)

    df["message"] = df.apply(msg, axis=1)

    # prioritize by expected value proxy: (1 - churn_prob) * aum for upsell, else churn_prob for retention
    df["priority"] = (1 - df["churn_prob"]) * df["aum"]

    cols = [
        "user_id", "band", "aum", "churn_prob", "last_intent", "nba_action", "message", "priority",
    ]
    out = df[cols].sort_values(["band", "priority"], ascending=[True, False])
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    out.to_csv(output_csv, index=False)
    return output_csv

