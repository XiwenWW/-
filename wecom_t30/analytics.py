from __future__ import annotations

import json
import os
from typing import Dict, List

import numpy as np
import pandas as pd


NEXT_BEST_ACTIONS: Dict[str, Dict[str, str]] = {
    # intent -> segment -> action
    "deposit_intent": {
        "1k": "推送零钱增值/定投入门，发放新客红包",
        "5w": "推荐固收+组合与定投计划，预约电话讲解",
        "20w": "安排资深顾问做资产配置方案，提供私募/高端固收",
    },
    "withdrawal_risk": {
        "1k": "风险提示与教育，提供流动性更好的替代方案",
        "5w": "邀请进行组合回顾，强调中短久期解决方案",
        "20w": "专属投顾一对一复盘与对冲建议，优先挽留",
    },
    "product_inquiry": {
        "1k": "发送产品清单与科普卡片，低门槛产品试用",
        "5w": "推介固收+/公募产品对比表，预约线上路演",
        "20w": "安排一对一方案沟通，预留私募额度",
    },
    "complaint": {
        "1k": "客服跟进并致歉，发放体验券",
        "5w": "绿色通道介入，回访确认体验恢复",
        "20w": "高优先级服务专席+补偿，用总经理名义致歉",
    },
    "risk_averse": {
        "1k": "主推保守型货基/短债基金",
        "5w": "固收+与目标日期混合配置方案",
        "20w": "多策略稳健组合，波动目标<5%",
    },
    "inactive": {
        "1k": "30日未活跃：发起关怀与首投奖励",
        "5w": "沉睡唤醒：邀约组合试投，限时返现",
        "20w": "RM电话关怀并邀约面谈，提供专属额度",
    },
    "high_value_signal": {
        "1k": "升级KYC并引导提升资金规划",
        "5w": "安排资深投顾与额度锁定",
        "20w": "私行转介、家族信托初评与税务筹划",
    },
    "kyc_issue": {
        "1k": "发送KYC指引，一键直达",
        "5w": "专属客服远程协助完成KYC",
        "20w": "上门或上门视频认证，安排RM全程协助",
    },
    "appointment_request": {
        "1k": "预约电话并发送产品材料",
        "5w": "安排视频会议并演示组合",
        "20w": "安排线下面谈，准备定制方案",
    },
}


def _priority_score(segment: str, intent: str, confidence: float) -> float:
    seg_weight = {"1k": 1.0, "5w": 1.6, "20w": 2.2}[segment]
    intent_weight = {
        "high_value_signal": 2.5,
        "withdrawal_risk": 2.2,
        "complaint": 2.0,
        "deposit_intent": 1.8,
        "appointment_request": 1.6,
        "product_inquiry": 1.4,
        "kyc_issue": 1.3,
        "risk_averse": 1.2,
        "inactive": 1.0,
    }.get(intent, 1.0)
    return float(seg_weight * intent_weight * (0.6 + 0.4 * confidence))


def summarize_t30(customers: pd.DataFrame, latest_pred: pd.DataFrame, out_dir: str) -> Dict[str, object]:
    os.makedirs(out_dir, exist_ok=True)

    # Segment summary
    seg_grp = customers.groupby("segment").agg(
        num_customers=("customer_id", "count"),
        aum_total=("aum_rmb", "sum"),
        aum_avg=("aum_rmb", "mean"),
    )

    engaged = latest_pred.groupby("segment").agg(engaged_customers=("customer_id", "count"))
    summary = seg_grp.join(engaged, how="left").fillna(0)
    summary["engagement_rate"] = summary["engaged_customers"] / summary["num_customers"].replace(0, np.nan)
    summary.reset_index().to_csv(os.path.join(out_dir, "t30_summary.csv"), index=False)

    # Intent distribution
    intent_dist = latest_pred.groupby(["segment", "predicted_intent"]).size().reset_index(name="count")
    intent_dist.to_csv(os.path.join(out_dir, "intent_distribution.csv"), index=False)

    return {
        "summary_path": os.path.join(out_dir, "t30_summary.csv"),
        "intent_dist_path": os.path.join(out_dir, "intent_distribution.csv"),
    }


def build_recommendations(customers: pd.DataFrame, latest_pred: pd.DataFrame, out_dir: str) -> str:
    # Work on a copy; latest_pred may already include segment/aum
    df = latest_pred.copy()

    # Coalesce possible suffix columns and ensure required fields
    for col in ("segment", "aum_rmb"):
        if col not in df.columns:
            if f"{col}_x" in df.columns:
                df[col] = df[f"{col}_x"]
            if f"{col}_y" in df.columns and col not in df.columns:
                df[col] = df[f"{col}_y"]
    if "segment" not in df.columns or "aum_rmb" not in df.columns:
        df = df.merge(customers[["customer_id", "segment", "aum_rmb"]], on="customer_id", how="left")

    actions: List[str] = []
    priorities: List[float] = []
    for _, row in df.iterrows():
        seg = row.get("segment", "1k")
        intent = row.get("predicted_intent", "inactive")
        conf = float(row.get("confidence", 0.5))
        action = NEXT_BEST_ACTIONS.get(intent, {}).get(seg, "常规关怀与产品介绍")
        score = _priority_score(seg, intent, conf)
        actions.append(action)
        priorities.append(score)

    df["next_best_action"] = actions
    df["priority_score"] = priorities

    out_path = os.path.join(out_dir, "nba_recommendations.csv")
    os.makedirs(out_dir, exist_ok=True)

    # Keep common useful columns if present
    keep_cols = [
        "customer_id",
        "segment",
        "aum_rmb",
        "ts",
        "text",
        "predicted_intent",
        "confidence",
        "next_best_action",
        "priority_score",
    ]
    cols = [c for c in keep_cols if c in df.columns]
    df = df[cols]

    df.sort_values(["priority_score", "aum_rmb"], ascending=[False, False]).to_csv(out_path, index=False)
    return out_path