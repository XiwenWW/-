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