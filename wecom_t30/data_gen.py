import os
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd


@dataclass
class SyntheticConfig:
    random_seed: int = 42
    # Number of customers per AUM segment
    customers_per_segment: Dict[str, int] | None = None
    # AUM representative values for segments (RMB)
    aum_values_by_segment: Dict[str, int] | None = None
    # Number of chat messages per customer (min, max)
    messages_per_customer: Tuple[int, int] = (1, 8)
    # Start date of the cohort (customers are onboarded in last 30 days)
    cohort_end_date: datetime = datetime.utcnow()

    def __post_init__(self) -> None:
        if self.customers_per_segment is None:
            self.customers_per_segment = {"1k": 300, "5w": 200, "20w": 100}
        if self.aum_values_by_segment is None:
            self.aum_values_by_segment = {"1k": 1000, "5w": 50000, "20w": 200000}


# Intent definitions for generating labeled text
INTENT_LABELS: List[str] = [
    "deposit_intent",
    "withdrawal_risk",
    "product_inquiry",
    "complaint",
    "risk_averse",
    "inactive",
    "high_value_signal",
    "kyc_issue",
    "appointment_request",
]

# Template snippets per intent to synthesize semi-realistic WeCom chats
INTENT_TEMPLATES: Dict[str, List[str]] = {
    "deposit_intent": [
        "准备加仓，理财怎么走?",
        "打算本周入金{amt}，有什么活动?",
        "工资刚到位，想定投方案",
    ],
    "withdrawal_risk": [
        "这波不太稳，我考虑赎回",
        "短期要用钱，能立即取出吗?",
        "最近回撤有点慌，想清仓",
    ],
    "product_inquiry": [
        "有低风险产品推荐吗?",
        "固收+产品年化多少?",
        "公募/私募额度还有吗?",
    ],
    "complaint": [
        "App老是闪退，体验太差",
        "客服一直占线，效率低",
        "扣费提醒为什么没收到?",
    ],
    "risk_averse": [
        "我接受波动小的，稳健为主",
        "本金安全最重要，先保守",
        "短久期、低波动优先",
    ],
    "inactive": [
        "(未回复)",
        "(超时未读)",
        "(仅打招呼无后续)",
    ],
    "high_value_signal": [
        "我这边有{amt}闲置资金，能安排专属顾问吗?",
        "打算做资产配置，额度在{amt}上下",
        "朋友推荐你们的家族信托，了解一下",
    ],
    "kyc_issue": [
        "开户失败怎么处理?",
        "身份认证过不了，总是提示照片不合规",
        "理财评测要怎么做?",
    ],
    "appointment_request": [
        "方便电话沟通吗?",
        "想约个时间当面聊产品",
        "周末你们营业吗，想过来一趟",
    ],
}


def _sample_intent_by_segment(segment: str) -> str:
    """Weighted sampling of intents by segment characteristics."""
    weights_by_segment = {
        "1k": {
            "deposit_intent": 0.20,
            "withdrawal_risk": 0.20,
            "product_inquiry": 0.20,
            "complaint": 0.10,
            "risk_averse": 0.10,
            "inactive": 0.10,
            "high_value_signal": 0.01,
            "kyc_issue": 0.05,
            "appointment_request": 0.04,
        },
        "5w": {
            "deposit_intent": 0.25,
            "withdrawal_risk": 0.10,
            "product_inquiry": 0.30,
            "complaint": 0.05,
            "risk_averse": 0.10,
            "inactive": 0.05,
            "high_value_signal": 0.05,
            "kyc_issue": 0.05,
            "appointment_request": 0.05,
        },
        "20w": {
            "deposit_intent": 0.20,
            "withdrawal_risk": 0.05,
            "product_inquiry": 0.35,
            "complaint": 0.05,
            "risk_averse": 0.10,
            "inactive": 0.02,
            "high_value_signal": 0.18,
            "kyc_issue": 0.02,
            "appointment_request": 0.03,
        },
    }
    labels = list(weights_by_segment[segment].keys())
    weights = list(weights_by_segment[segment].values())
    return random.choices(labels, weights=weights, k=1)[0]


def _render_text(intent: str, aum_rmb: int) -> str:
    amt_choice = random.choice([
        f"{aum_rmb:,}",
        f"{int(aum_rmb*1.5):,}",
        f"{int(aum_rmb/2):,}",
        "20,000",
        "50,000",
        "200,000",
    ])
    template = random.choice(INTENT_TEMPLATES[intent])
    return template.replace("{amt}", amt_choice)


def generate_synthetic_dataset(config: SyntheticConfig, base_dir: str = "./") -> Dict[str, pd.DataFrame]:
    """Generate synthetic T+30 dataset and save to disk.

    Returns a dict with DataFrames: customers, messages.
    """
    random.seed(config.random_seed)
    np.random.seed(config.random_seed)

    customers: List[Dict[str, object]] = []
    messages: List[Dict[str, object]] = []

    cohort_start_date = config.cohort_end_date - timedelta(days=30)

    customer_index = 1
    for segment, num_customers in config.customers_per_segment.items():
        for _ in range(num_customers):
            customer_id = f"C{customer_index:05d}"
            aum_rmb = int(np.random.normal(
                loc=config.aum_values_by_segment[segment], scale=max(500, config.aum_values_by_segment[segment] * 0.15)
            ))
            aum_rmb = max(300, aum_rmb)
            onboard_dt = cohort_start_date + timedelta(days=random.randint(0, 29))

            customers.append(
                {
                    "customer_id": customer_id,
                    "segment": segment,
                    "aum_rmb": aum_rmb,
                    "onboard_date": onboard_dt.date().isoformat(),
                }
            )

            msg_count = random.randint(*config.messages_per_customer)
            for m in range(msg_count):
                intent = _sample_intent_by_segment(segment)
                text = _render_text(intent, aum_rmb)
                msg_time = onboard_dt + timedelta(days=random.randint(0, 29), hours=random.randint(8, 21), minutes=random.randint(0, 59))
                messages.append(
                    {
                        "message_id": f"M{customer_index:05d}_{m+1}",
                        "customer_id": customer_id,
                        "ts": msg_time.isoformat(timespec="seconds"),
                        "text": text,
                        "intent_label": intent,
                    }
                )

            customer_index += 1

    customers_df = pd.DataFrame(customers)
    messages_df = pd.DataFrame(messages)

    out_dir = os.path.join(base_dir, "data")
    os.makedirs(out_dir, exist_ok=True)
    customers_df.to_csv(os.path.join(out_dir, "customers.csv"), index=False)
    messages_df.to_csv(os.path.join(out_dir, "messages.csv"), index=False)

    return {"customers": customers_df, "messages": messages_df}


if __name__ == "__main__":
    cfg = SyntheticConfig()
    generate_synthetic_dataset(cfg, base_dir=".")
    print("Synthetic data generated under ./data")