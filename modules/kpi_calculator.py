import pandas as pd


def format_naira(value):
    """
    Format numeric value as Nigerian Naira.
    """
    try:
        return f"₦{value:,.0f}"
    except Exception:
        return "₦0"


def calculate_revenue_kpis(revenue_df: pd.DataFrame) -> dict:
    """
    Calculate revenue KPIs from revenue data.
    Expected columns:
    expected_revenue, actual_revenue
    """
    if revenue_df.empty:
        return {
            "expected_revenue": 0,
            "actual_revenue": 0,
            "revenue_gap": 0,
            "revenue_realization_rate": 0
        }

    expected = revenue_df["expected_revenue"].sum()
    actual = revenue_df["actual_revenue"].sum()
    gap = expected - actual

    realization_rate = (actual / expected * 100) if expected > 0 else 0

    return {
        "expected_revenue": expected,
        "actual_revenue": actual,
        "revenue_gap": gap,
        "revenue_realization_rate": realization_rate
    }


def calculate_operations_kpis(operations_df: pd.DataFrame) -> dict:
    """
    Calculate operations KPIs from vessel operations data.
    Expected columns:
    arrival_time, berth_time, departure_time
    """
    if operations_df.empty:
        return {
            "total_vessels": 0,
            "avg_turnaround_hours": 0,
            "delayed_vessels": 0,
            "delay_rate": 0
        }

    df = operations_df.copy()

    df["arrival_time"] = pd.to_datetime(df["arrival_time"])
    df["departure_time"] = pd.to_datetime(df["departure_time"])

    df["turnaround_hours"] = (
        df["departure_time"] - df["arrival_time"]
    ).dt.total_seconds() / 3600

    total_vessels = len(df)
    avg_turnaround = df["turnaround_hours"].mean()
    delayed_vessels = df[df["turnaround_hours"] > 72].shape[0]
    delay_rate = (delayed_vessels / total_vessels * 100) if total_vessels > 0 else 0

    return {
        "total_vessels": total_vessels,
        "avg_turnaround_hours": avg_turnaround,
        "delayed_vessels": delayed_vessels,
        "delay_rate": delay_rate
    }


def remove_id_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove ID-related columns from tables before display.
    """
    if df.empty:
        return df

    id_columns = [
        col for col in df.columns
        if col.lower() in ["id", "record_id", "user_id", "vessel_id", "revenue_id"]
        or col.lower().endswith("_id")
    ]

    return df.drop(columns=id_columns, errors="ignore")