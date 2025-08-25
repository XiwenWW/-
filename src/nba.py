from __future__ import annotations
from typing import Dict
import pandas as pd


def recommend_action(row: pd.Series) -> Dict[str, str]:
    group = row["aum_group"]
    intent = row["intent_pred"]
    churn_p = row["churn_prob"]

    priority = "normal"
    if group == "20w":
        priority = "vip"
    elif group == "5w":
        priority = "high"

    action = "send_greeting_template"
    if intent == "purchase":
        if group == "1k":
            action = "push_low_threshold_fund"
        elif group == "5w":
            action = "advisor_call_with_bundle"
        else:
            action = "vip_manager_call_and_offer_new_issue"
    elif intent == "redeem":
        if churn_p > 0.5:
            action = "retention_call_with_fee_waiver"
        else:
            action = "share_switching_suggestion"
    elif intent == "info":
        action = "send_product_brief_and_nav_updates"
    elif intent == "complaint":
        action = "escalate_ticket_and_followup"
    else:
        action = "send_checkin_and_needs_survey"

    # fine-tune by churn risk
    if churn_p > 0.7:
        priority = "urgent"
    elif churn_p > 0.5 and priority != "vip":
        priority = "high"

    return {"priority": priority, "action": action}