from pathlib import Path

import pandas as pd


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "train.csv"


def load_dataset() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH)


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    order_date = pd.to_datetime(df["Order Date"], format="%d/%m/%Y", errors="coerce")
    ship_date = pd.to_datetime(df["Ship Date"], format="%d/%m/%Y", errors="coerce")
    df = df.assign(order_date=order_date, ship_date=ship_date)
    df["ship_lag_days"] = (df["ship_date"] - df["order_date"]).dt.days
    return df


def test_dataset_has_no_duplicate_rows():
    df = load_dataset()
    duplicated_rows = df.duplicated().sum()
    assert duplicated_rows == 0, f"Se encontraron {duplicated_rows} filas duplicadas exactas."


def test_ship_lag_within_expected_window():
    df = parse_dates(load_dataset())
    assert df["ship_lag_days"].notna().all(), "Existen lags logísticos nulos tras el parseo de fechas."
    min_lag = df["ship_lag_days"].min()
    max_lag = df["ship_lag_days"].max()
    assert min_lag >= 0, f"Se detectó ship lag negativo ({min_lag})."
    assert max_lag <= 14, f"Ship lag superior a 14 días detectado ({max_lag})."


def test_segment_and_shipmode_values_are_known():
    df = load_dataset()
    expected_segments = {"Consumer", "Corporate", "Home Office"}
    expected_ship_modes = {"Standard Class", "Second Class", "First Class", "Same Day"}

    assert set(df["Segment"].unique()) <= expected_segments, (
        "Se encontraron segmentos inesperados en los datos raw."
    )
    assert set(df["Ship Mode"].unique()) <= expected_ship_modes, (
        "Se encontraron modos de envío inesperados en los datos raw."
    )
