import os
import random
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd
from faker import Faker


fake = Faker("zh_CN")


AUM_BANDS = [
    ("1k", 500, 1_000, 2_000),       # low asset clients
    ("5w", 1200, 30_000, 80_000),    # mass affluent
    ("20w", 800, 200_000, 600_000),  # affluent
]


@dataclass
class SynthConfig:
    seed: int = 42
    n_days: int = 30
    # engagement intensity factors per aum band
    chat_rate: Dict[str, float] = None
    view_rate: Dict[str, float] = None

    def __post_init__(self):
        if self.chat_rate is None:
            self.chat_rate = {"1k": 0.20, "5w": 0.35, "20w": 0.45}
        if self.view_rate is None:
            self.view_rate = {"1k": 0.30, "5w": 0.55, "20w": 0.70}


INTENTS = [
    ("资讯", ["早间资讯", "市场点评", "收盘复盘", "利率消息"]),
    ("理财", ["基金定投", "固收产品", "理财计划", "现金管理"]),
    ("产品咨询", ["开户流程", "手续费", "ETF申购", "私募问询"]),
    ("抱怨", ["手续费太高", "服务响应慢", "产品不透明", "体验不好"]),
    ("风险偏好", ["保守型", "稳健型", "平衡型", "进取型"]),
]


def _sample_chat_text(intent: str) -> str:
    base = {
        "资讯": ["想了解一下今天的市场情况", "有最新的研究报告吗", "能发下收盘点评吗"],
        "理财": [
            "我想做基金定投，有什么组合推荐",
            "有没有稳健一点的固收+",
            "现金闲置一周，如何配置",
        ],
        "产品咨询": ["ETF怎么申购", "开户需要哪些材料", "手续费能优惠吗"],
        "抱怨": [
            "昨天咨询没人回",
            "产品说明不清楚",
            "体验一般，流程太多",
        ],
        "风险偏好": ["我比较保守", "可以稍微激进一点", "不想亏本，稳一点"],
    }
    return random.choice(base[intent])


def _generate_customers_per_band(band: str, n_users: int, low: int, high: int) -> pd.DataFrame:
    rows = []
    for i in range(n_users):
        user_id = f"u_{band}_{i:04d}"
        city = fake.city_name()
        age = np.random.randint(22, 65)
        risk = random.choice(["保守", "稳健", "平衡", "进取"])
        aum = int(np.random.normal(loc=(low + high) / 2, scale=(high - low) / 6))
        aum = max(low, min(high, aum))
        rows.append({
            "user_id": user_id,
            "band": band,
            "city": city,
            "age": age,
            "risk_pref": risk,
            "aum": aum,
        })
    return pd.DataFrame(rows)


def _generate_engagement(users: pd.DataFrame, cfg: SynthConfig) -> pd.DataFrame:
    records: List[dict] = []
    for _, row in users.iterrows():
        chat_lambda = cfg.chat_rate[row.band] * 1.4
        view_lambda = cfg.view_rate[row.band] * 2.0
        for d in range(cfg.n_days):
            chats = np.random.poisson(chat_lambda)
            views = np.random.poisson(view_lambda)
            clicks = np.random.binomial(n=max(views, 1), p=0.25)
            tasks = np.random.binomial(n=2, p=0.15)
            records.append({
                "user_id": row.user_id,
                "day": d + 1,
                "chat_cnt": int(chats),
                "view_cnt": int(views),
                "click_cnt": int(clicks),
                "task_done": int(tasks),
            })
    return pd.DataFrame(records)


def _generate_chat_logs(users: pd.DataFrame, cfg: SynthConfig) -> pd.DataFrame:
    logs = []
    for _, row in users.iterrows():
        # expected chat messages across 30 days
        n = np.random.poisson(lam=cfg.chat_rate[row.band] * cfg.n_days * 1.5)
        for _ in range(n):
            intent = random.choices(
                [i[0] for i in INTENTS],
                weights=[35, 25, 20, 10, 10],
                k=1,
            )[0]
            logs.append({
                "user_id": row.user_id,
                "text": _sample_chat_text(intent),
                "intent": intent,
            })
    return pd.DataFrame(logs)


def generate_all(output_dir: str = "data/synth", cfg: SynthConfig = SynthConfig()):
    np.random.seed(cfg.seed)
    random.seed(cfg.seed)
    os.makedirs(output_dir, exist_ok=True)

    frames = []
    for band, n_users, low, high in AUM_BANDS:
        frames.append(_generate_customers_per_band(band, n_users, low, high))
    users = pd.concat(frames, ignore_index=True)

    engage = _generate_engagement(users, cfg)
    chat = _generate_chat_logs(users, cfg)

    users_path = os.path.join(output_dir, "customers.csv")
    engage_path = os.path.join(output_dir, "engagement.csv")
    chat_path = os.path.join(output_dir, "chat_logs.csv")

    users.to_csv(users_path, index=False)
    engage.to_csv(engage_path, index=False)
    chat.to_csv(chat_path, index=False)

    return {"customer": users_path, "engage": engage_path, "chat": chat_path}

from __future__ import annotations
import random
import string
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
import pandas as pd
from textblob import TextBlob

from .types import AUM_GROUPS, INTENTS

@dataclass
class SynthConfig:
    n_customers: int
    random_seed: int


INTENT_TEMPLATES = {
    "purchase": [
        "我想申购{prod} {amt}",
        "打算买入{prod}，额度{amt}",
        "请帮我下单购买{prod} {amt}",
    ],
    "redeem": [
        "准备赎回{prod} {amt}",
        "把{prod}赎回一些，{amt}",
        "想把持仓{prod}取出{amt}",
    ],
    "info": [
        "{prod}最近表现怎么样？",
        "这个月净值波动如何？",
        "请发我一份产品资料和费率说明",
    ],
    "complaint": [
        "服务太慢了，已经等了很久",
        "应用老是卡顿，体验不好",
        "净值通知不及时，影响操作",
    ],
    "greeting": [
        "你好，在吗？",
        "辛苦啦，早上好",
        "有空吗？想咨询一下",
    ],
}

PRODUCTS = ["固收增强A", "权益精选B", "量化中性C", "货币D"]
AMOUNTS = ["1千元", "5万元", "20万元", "50万元", "1000元"]


def _random_text(intent: str) -> str:
    tpl = random.choice(INTENT_TEMPLATES[intent])
    return tpl.format(prod=random.choice(PRODUCTS), amt=random.choice(AMOUNTS))


def _sentiment(text: str) -> float:
    return float(TextBlob(text).sentiment.polarity)


def generate(n_customers: int, seed: int) -> pd.DataFrame:
    random.seed(seed)
    np.random.seed(seed)

    aum_group = np.random.choice(AUM_GROUPS, size=n_customers, p=[0.6, 0.3, 0.1])

    last_30d_msgs = np.random.poisson(lam=[12, 20, 32][0], size=n_customers)
    # Calibrate per group
    group_to_lambda = {"1k": 8, "5w": 16, "20w": 24}
    last_30d_msgs = np.array([np.random.poisson(group_to_lambda[g]) for g in aum_group])

    sessions = np.maximum(1, (last_30d_msgs // np.random.randint(3, 7, size=n_customers)))
    response_minutes_avg = np.clip(
        np.random.normal(loc=[30, 20, 15][0], scale=8, size=n_customers), 1, 120
    )
    # group calibration for response time expectation
    group_time_bias = {"1k": 35, "5w": 22, "20w": 15}
    response_minutes_avg = np.array(
        [
            np.clip(np.random.normal(loc=group_time_bias[g], scale=7), 2, 120)
            for g in aum_group
        ]
    )

    # Intent distribution shifts with AUM
    intent_weights = {
        "1k": [0.20, 0.15, 0.45, 0.10, 0.10],
        "5w": [0.30, 0.18, 0.35, 0.07, 0.10],
        "20w": [0.38, 0.20, 0.28, 0.04, 0.10],
    }

    intents = [
        np.random.choice(INTENTS, p=intent_weights[g])
        for g in aum_group
    ]

    # Build chat texts sampled from templates per message, keep most recent message as proxy
    texts: List[str] = []
    sentiments: List[float] = []
    for intent in intents:
        text = _random_text(intent)
        texts.append(text)
        sentiments.append(_sentiment(text))

    # Product holdings diversity proxy
    holdings_cnt = np.array([{"1k": 1, "5w": 2, "20w": 3}[g] for g in aum_group])

    # Target: churn in next 30 days; heuristic label based on inactivity + sentiment + group
    inactivity_score = np.clip(1.0 - (last_30d_msgs / (last_30d_msgs.max() + 1e-9)), 0, 1)
    sentiment_penalty = np.clip((0.2 - np.array(sentiments)), 0, 1)
    group_base = np.array([{"1k": 0.18, "5w": 0.12, "20w": 0.08}[g] for g in aum_group])
    churn_prob = 0.5 * inactivity_score + 0.3 * sentiment_penalty + group_base
    churn_prob = np.clip(churn_prob, 0.02, 0.9)
    churn = (np.random.rand(n_customers) < churn_prob).astype(int)

    df = pd.DataFrame(
        {
            "user_id": ["U" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=7)) for _ in range(n_customers)],
            "aum_group": aum_group,
            "msgs_30d": last_30d_msgs,
            "sessions_30d": sessions,
            "avg_resp_min": response_minutes_avg,
            "last_intent": intents,
            "last_text": texts,
            "sentiment": sentiments,
            "holdings_cnt": holdings_cnt,
            "label_churn": churn,
        }
    )
    return df