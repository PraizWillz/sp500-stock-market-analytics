"""
S&P 500 Stock Market Analytics Project
AnalystLab Africa - Week 6
Track A: Data Analytics

Purpose:
Reproduce the cleaned and engineered stock
market dataset from the original CSV file.
"""

from pathlib import Path
import pandas as pd
import numpy as np


def prepare_data(input_path, output_path):

    # 1. Load original dataset
    df = pd.read_csv(input_path)

    required_columns = [
        "symbol", "date", "open",
        "high", "low", "close", "volume"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df["date"] = pd.to_datetime(df["date"])

    original_record_count = len(df)

    # 2. Validate duplicate records
    if df.duplicated().any():
        raise ValueError("Duplicate records detected.")

    if df.duplicated(["symbol", "date"]).any():
        raise ValueError(
            "Duplicate symbol-date records detected."
        )

    # 3. Assess historical coverage
    stock_history = df.groupby("symbol")["date"].agg(
        ["count", "min", "max"]
    )

    incomplete_history = stock_history[
        stock_history["count"] < df["date"].nunique()
    ]

    # 4. Preserve original dataset
    df_clean = df.copy()

    # 5. Create data-quality flags
    price_cols = ["open", "high", "low", "close"]

    df_clean["missing_price_flag"] = (
        df_clean[price_cols].isna().any(axis=1)
    )

    df_clean["zero_volume_flag"] = (
        df_clean["volume"] == 0
    )

    df_clean["ohlc_issue_flag"] = (
        (df_clean["high"] < df_clean["low"])
        | (df_clean["high"] < df_clean["open"])
        | (df_clean["high"] < df_clean["close"])
        | (df_clean["low"] > df_clean["open"])
        | (df_clean["low"] > df_clean["close"])
    )

    df_clean["incomplete_history_flag"] = (
        df_clean["symbol"].isin(
            incomplete_history.index
        )
    )

    # 6. Sort chronologically within each stock
    df_clean = df_clean.sort_values(
        ["symbol", "date"]
    ).reset_index(drop=True)

    # 7. Calendar features
    df_clean["year"] = df_clean["date"].dt.year
    df_clean["month"] = df_clean["date"].dt.month
    df_clean["quarter"] = df_clean["date"].dt.quarter

    # 8. Previous closing price
    df_clean["previous_close"] = (
        df_clean.groupby("symbol")["close"].shift(1)
    )

    # 9. Daily price change
    df_clean["daily_price_change"] = (
        df_clean["close"]
        - df_clean["previous_close"]
    )

    # 10. Daily percentage return
    df_clean["daily_return_pct"] = (
        df_clean["daily_price_change"]
        / df_clean["previous_close"]
        * 100
    )

    # 11. Daily trading range
    df_clean["daily_trading_range"] = (
        df_clean["high"] - df_clean["low"]
    )

    df_clean.loc[
        df_clean["ohlc_issue_flag"],
        "daily_trading_range"
    ] = np.nan

    # 12. Moving averages
    df_clean["ma_20"] = (
        df_clean.groupby("symbol")["close"]
        .transform(
            lambda x: x.rolling(
                window=20,
                min_periods=20
            ).mean()
        )
    )

    df_clean["ma_50"] = (
        df_clean.groupby("symbol")["close"]
        .transform(
            lambda x: x.rolling(
                window=50,
                min_periods=50
            ).mean()
        )
    )

    # 13. Trading-session gap identification
    trading_dates = sorted(
        df_clean["date"].unique()
    )

    date_order = {
        date: i
        for i, date in enumerate(trading_dates)
    }

    session_number = df_clean["date"].map(
        date_order
    )

    session_gap = session_number.groupby(
        df_clean["symbol"]
    ).diff()

    df_clean["trading_gap_flag"] = (
        session_gap > 1
    )

    # 14. Return-quality screening
    questionable_close = (
        df_clean["ohlc_issue_flag"]
        | df_clean["zero_volume_flag"]
    )

    previous_questionable = (
        questionable_close.groupby(
            df_clean["symbol"]
        ).shift(1, fill_value=False)
    )

    df_clean["return_quality_flag"] = (
        questionable_close
        | previous_questionable
        | df_clean["trading_gap_flag"]
    )

    # 15. Extreme-return identification
    df_clean["extreme_return_flag"] = (
        df_clean["daily_return_pct"].abs() >= 50
    )

    # 16. Screen questionable returns
    df_clean["screened_return_pct"] = (
        df_clean["daily_return_pct"].mask(
            df_clean["return_quality_flag"]
        )
    )

    # 17. Final validation
    if len(df_clean) != original_record_count:
        raise ValueError(
            "Original record count was not preserved."
        )

    if df_clean.duplicated(["symbol", "date"]).any():
        raise ValueError(
            "Duplicate symbol-date records detected."
        )

    # 18. Export processed dataset
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df_clean.to_csv(
        output_path,
        index=False
    )

    # 19. Preparation summary
    print("Data preparation completed successfully.")
    print("Original shape:", df.shape)
    print("Processed shape:", df_clean.shape)
    print("Unique symbols:", df_clean["symbol"].nunique())

    print(
        "Valid screened returns:",
        df_clean["screened_return_pct"].count()
    )

    print(
        "Duplicate symbol-date records:",
        df_clean.duplicated(["symbol", "date"]).sum()
    )

    print("Output location:", output_path)

    return df_clean


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parents[1]

    input_path = (
        project_root
        / "data"
        / "S&P 500 Stock Prices 2014-2017.csv"
    )

    output_path = (
        project_root
        / "data"
        / "sp500_cleaned_data.csv"
    )

    prepare_data(input_path, output_path)
