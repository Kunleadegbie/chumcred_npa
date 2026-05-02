import pandas as pd


def calculate_revenue_gap(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add revenue gap and realization rate columns.
    """
    if df.empty:
        return df

    df = df.copy()

    df["revenue_gap"] = df["expected_revenue"] - df["actual_revenue"]

    df["realization_rate"] = df.apply(
        lambda row: (row["actual_revenue"] / row["expected_revenue"] * 100)
        if row["expected_revenue"] > 0 else 0,
        axis=1
    )

    return df


def flag_revenue_leakages(df: pd.DataFrame) -> pd.DataFrame:
    """
    Flag records where revenue gap is material.
    """
    if df.empty:
        return df

    df = calculate_revenue_gap(df)

    df["risk_flag"] = df.apply(
        lambda row: "High Risk"
        if row["revenue_gap"] >= 10000000
        else "Medium Risk"
        if row["revenue_gap"] >= 5000000
        else "Low Risk",
        axis=1
    )

    return df


def revenue_by_port(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize revenue performance by port.
    """
    if df.empty:
        return df

    summary = (
        df.groupby("port", as_index=False)
        .agg(
            expected_revenue=("expected_revenue", "sum"),
            actual_revenue=("actual_revenue", "sum")
        )
    )

    summary["revenue_gap"] = summary["expected_revenue"] - summary["actual_revenue"]
    summary["realization_rate"] = summary.apply(
        lambda row: (row["actual_revenue"] / row["expected_revenue"] * 100)
        if row["expected_revenue"] > 0 else 0,
        axis=1
    )

    return summary