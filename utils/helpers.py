import csv
import pandas as pd


def smart_read_csv(path: str) -> pd.DataFrame:
    """
    Reads normal and badly formatted CSV files.
    Repairs cases where rows were pasted as one quoted column.
    """
    try:
        df = pd.read_csv(path, encoding="utf-8-sig")
    except Exception:
        df = pd.read_csv(
            path,
            encoding="utf-8-sig",
            engine="python",
            quoting=csv.QUOTE_NONE
        )

    df.columns = (
        df.columns.astype(str)
        .str.replace('"', '', regex=False)
        .str.strip()
        .str.lower()
    )

    if len(df.columns) == 1 and "," in df.columns[0]:
        single_col = df.columns[0]

        rows = (
            df[single_col]
            .astype(str)
            .str.replace('"', '', regex=False)
            .str.split(",", expand=True)
        )

        headers = single_col.replace('"', "").split(",")
        rows.columns = [h.strip().lower() for h in headers]
        df = rows

    df.columns = (
        df.columns.astype(str)
        .str.replace('"', '', regex=False)
        .str.strip()
        .str.lower()
    )

    return df


def clean_numeric_columns(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    df = df.copy()

    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df