from pathlib import Path

import pandas as pd


def test_ship_lag_is_non_negative():
    data_path = Path(__file__).resolve().parents[1] / "data" / "raw" / "train.csv"
    df_raw = pd.read_csv(data_path)

    order_date = pd.to_datetime(df_raw["Order Date"], format="%d/%m/%Y", errors="coerce")
    ship_date = pd.to_datetime(df_raw["Ship Date"], format="%d/%m/%Y", errors="coerce")

    if order_date.isna().any() or ship_date.isna().any():
        order_date = pd.to_datetime(df_raw["Order Date"], errors="coerce")
        ship_date = pd.to_datetime(df_raw["Ship Date"], errors="coerce")

    ship_lag_days = (ship_date - order_date).dt.days

    assert ship_lag_days.notna().all(), "Fechas inválidas detectadas en los datos raw."
    assert (ship_lag_days >= 0).all(), "Se encontraron envíos previos a la fecha del pedido."


def test_sales_are_positive_and_not_null():
    data_path = Path(__file__).resolve().parents[1] / "data" / "raw" / "train.csv"
    df_raw = pd.read_csv(data_path)

    sales = pd.to_numeric(df_raw["Sales"], errors="coerce")

    assert sales.notna().all(), "Se detectaron valores de ventas no numéricos en los datos raw."
    assert (sales >= 0).all(), "Existen ventas negativas en los datos raw."
