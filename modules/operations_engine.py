import pandas as pd


def prepare_operations_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["arrival_time"] = pd.to_datetime(df["arrival_time"], errors="coerce")
    df["berth_time"] = pd.to_datetime(df["berth_time"], errors="coerce")
    df["departure_time"] = pd.to_datetime(df["departure_time"], errors="coerce")

    df["waiting_hours"] = (
        df["berth_time"] - df["arrival_time"]
    ).dt.total_seconds() / 3600

    df["turnaround_hours"] = (
        df["departure_time"] - df["arrival_time"]
    ).dt.total_seconds() / 3600

    df["delay_status"] = df["turnaround_hours"].apply(
        lambda x: "Delayed" if x > 72 else "On Track"
    )

    return df


def operations_by_port(df: pd.DataFrame) -> pd.DataFrame:
    df = prepare_operations_data(df)

    summary = (
        df.groupby("port", as_index=False)
        .agg(
            total_vessels=("vessel_name", "count"),
            avg_waiting_hours=("waiting_hours", "mean"),
            avg_turnaround_hours=("turnaround_hours", "mean")
        )
    )

    return summary