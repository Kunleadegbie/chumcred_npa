import pandas as pd
from modules.revenue_engine import flag_revenue_leakages
from modules.operations_engine import prepare_operations_data


def detect_revenue_anomalies(revenue_df: pd.DataFrame) -> pd.DataFrame:
    df = flag_revenue_leakages(revenue_df)

    anomalies = df[
        (df["risk_flag"] == "High Risk") |
        (df["revenue_gap"] > 10000000)
    ].copy()

    anomalies["alert_type"] = "Revenue Leakage Risk"
    anomalies["recommended_action"] = (
        "Review billing record, confirm expected charge, and reconcile payment."
    )

    return anomalies


def detect_operations_anomalies(operations_df: pd.DataFrame) -> pd.DataFrame:
    df = prepare_operations_data(operations_df)

    anomalies = df[df["turnaround_hours"] > 72].copy()

    anomalies["alert_type"] = "Operational Delay Risk"
    anomalies["recommended_action"] = (
        "Investigate berth delay, cargo handling bottleneck, or evacuation issue."
    )

    return anomalies