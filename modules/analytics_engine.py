import pandas as pd

from modules.revenue_engine import revenue_by_port, flag_revenue_leakages
from modules.operations_engine import operations_by_port, prepare_operations_data


def generate_revenue_recommendations(revenue_df: pd.DataFrame) -> list:
    df = flag_revenue_leakages(revenue_df)

    recommendations = []

    total_expected = df["expected_revenue"].sum()
    total_actual = df["actual_revenue"].sum()
    total_gap = total_expected - total_actual

    if total_expected > 0:
        gap_rate = total_gap / total_expected * 100
    else:
        gap_rate = 0

    if gap_rate >= 10:
        recommendations.append(
            "Revenue gap is above 10%. NPA should prioritize reconciliation of high-value revenue lines and enforce stricter billing validation."
        )
    elif gap_rate >= 5:
        recommendations.append(
            "Revenue gap is moderate. Management should review ports and revenue types with repeated shortfalls."
        )
    else:
        recommendations.append(
            "Revenue realization is relatively strong. Continue monitoring for isolated leakages and delayed collections."
        )

    high_risk_count = df[df["risk_flag"] == "High Risk"].shape[0]

    if high_risk_count > 0:
        recommendations.append(
            f"{high_risk_count} high-risk revenue record(s) detected. Immediate audit review is recommended."
        )

    port_summary = revenue_by_port(df)

    if not port_summary.empty:
        worst_port = port_summary.sort_values("revenue_gap", ascending=False).iloc[0]
        recommendations.append(
            f"{worst_port['port']} currently shows the highest revenue gap. Focused review is recommended for that port."
        )

    return recommendations


def generate_operations_recommendations(operations_df: pd.DataFrame) -> list:
    df = prepare_operations_data(operations_df)

    recommendations = []

    avg_turnaround = df["turnaround_hours"].mean()
    delayed_count = df[df["delay_status"] == "Delayed"].shape[0]

    if avg_turnaround > 72:
        recommendations.append(
            "Average vessel turnaround exceeds 72 hours. NPA should review berth allocation, cargo handling, and evacuation processes."
        )
    else:
        recommendations.append(
            "Average turnaround time is within acceptable monitoring range, but continuous tracking is recommended."
        )

    if delayed_count > 0:
        recommendations.append(
            f"{delayed_count} delayed vessel(s) detected. Operations team should investigate specific delay causes."
        )

    port_summary = operations_by_port(df)

    if not port_summary.empty:
        slowest_port = port_summary.sort_values(
            "avg_turnaround_hours",
            ascending=False
        ).iloc[0]

        recommendations.append(
            f"{slowest_port['port']} has the highest average turnaround time and should be prioritized for operational review."
        )

    return recommendations


def generate_executive_ai_summary(revenue_df: pd.DataFrame, operations_df: pd.DataFrame) -> str:
    revenue_recs = generate_revenue_recommendations(revenue_df)
    operations_recs = generate_operations_recommendations(operations_df)

    summary = "AI Intelligence Summary:\n\n"

    summary += "Revenue Insights:\n"
    for rec in revenue_recs:
        summary += f"- {rec}\n"

    summary += "\nOperations Insights:\n"
    for rec in operations_recs:
        summary += f"- {rec}\n"

    return summary


def generate_ai_recommendation_summary(revenue_df, operations_df):
    summary = ""

    total_expected = revenue_df["expected_revenue"].sum()
    total_actual = revenue_df["actual_revenue"].sum()

    if total_expected > 0:
        gap_rate = (total_expected - total_actual) / total_expected * 100
    else:
        gap_rate = 0

    if gap_rate > 10:
        summary += "Revenue leakage is high. Immediate audit and reconciliation required.\n"
    elif gap_rate > 5:
        summary += "Moderate revenue gap detected. Monitor high-risk transactions.\n"
    else:
        summary += "Revenue performance is within acceptable range.\n"

    avg_turnaround = operations_df["turnaround_hours"].mean()

    if avg_turnaround > 72:
        summary += "Operational delays detected. Review berth allocation and cargo handling.\n"
    else:
        summary += "Operational performance is stable.\n"

    return summary