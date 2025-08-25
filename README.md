WeCom T+30 Customer AI Project

Overview

This project simulates a WeCom (企业微信) T+30 customer management workflow with AI models:
- Synthetic data for customers segmented by AUM bands: 1k, 5w, 20w+
- Chinese NLP intent classifier for chat messages (fastText-like baseline with scikit-learn)
- Churn propensity model using T+30 engagement and asset signals
- Campaign engine: Next-Best-Action (NBA) and message generation per segment

How to run

1) Create and activate a virtual environment (optional)
2) Install dependencies:
   pip install -r requirements.txt
3) Run the end-to-end pipeline:
   python -m src.run_pipeline

Outputs

- data/synth/*.csv: synthetic datasets
- models/*.pkl: trained models
- outputs/recommendations.csv: NBA recommendations

Notes

All data is synthetic and for demonstration only. Chinese text is generated for intents: 资讯、理财、抱怨、产品咨询、风险偏好等。

## WeCom T+30 Customer NLP + NBA Demo

This project simulates a WeCom (企业微信) T+30 customer-operation pipeline focused on AUM groups 1k, 5w, 20w.

It includes:
- Synthetic data generator for customer engagement and chats
- TF-IDF intent classifier trained on generated chat texts
- Churn-risk classifier using engagement + sentiment + AUM features
- Next-Best-Action engine combining AUM, intent, and risk

### Quickstart

```bash
bash run.sh
```

Artifacts:
- `data/synth_t30.csv`: synthetic dataset
- `artifacts/intent_model.joblib`, `artifacts/churn_model.joblib`
- `outputs/scored_actions.csv`: intent, churn probability, and recommended actions per customer