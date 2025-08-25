WeCom T+30 Customer NLP Demo

Overview

- Synthetic WeCom customer dataset with AUM segments: 1k, 5w, 20w, AUM+ (高净值)
- T+30 window analysis for new/activated customers
- Lightweight Chinese NLP intent model for chats to detect意图: 投顾咨询、风险顾虑、开户/绑卡、产品兴趣、赎回/离场等
- Next-Best-Action (NBA) engine: 优先级、触达渠道、个性化话术

Quickstart

1) Create venv and install
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt

2) Run end-to-end pipeline
   python -m t30.run

Outputs

- data/synthetic_customers.csv — 客户画像（含AUM分组、近30天活跃、资产变化等）
- data/synthetic_chats.csv — 企业微信对话（时间、角色、文本、意图标签-半监督）
- outputs/segment_report.csv — 分层指标
- outputs/intent_report.csv — NLP意图分布
- outputs/next_best_actions.csv — 客户级下一步动作与个性化话术

Architecture

- t30/data_gen.py — 生成客户与对话数据
- t30/nlp.py — 中文分词与意图分类模型（sklearn + jieba）
- t30/analysis.py — T+30 分析 / 评分 / NBA
- t30/run.py — CLI入口

Notes

- 所有数据均为虚构并随机生成，仅用于演示
- 模型可替换为更强中文NLP（如 fastText、transformers）以获得更高效果

# WeCom T+30 Customer NLP + Analytics (Synthetic Demo)

This demo generates synthetic WeCom (企业微信) customer data for AUM segments `1k`, `5w`, `20w`, trains a simple jieba+NaiveBayes intent classifier, and produces T+30 analytics plus Next-Best-Actions.

## Quickstart

```bash
pip install -r requirements.txt
python -m wecom_t30.cli --base_dir .
```

Artifacts:
- `data/` synthetic `customers.csv` and `messages.csv`
- `models/intent_pipeline.pkl` trained classifier
- `reports/<timestamp>/` with:
  - `latest_predictions.csv` per-customer latest intent + confidence
  - `t30_summary.csv` segment AUM and engagement summary
  - `intent_distribution.csv` intent counts by segment
  - `nba_recommendations.csv` prioritized next-best-actions

## Notes
- All data is randomly generated for demonstration only.
- Intent set includes: deposit_intent, withdrawal_risk, product_inquiry, complaint, risk_averse, inactive, high_value_signal, kyc_issue, appointment_request.