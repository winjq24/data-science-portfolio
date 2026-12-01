"""Compare March 2023 station series from the original AQHI course-project extract."""
import argparse
from pathlib import Path

import pandas as pd


def paired_hourly(path):
    raw = pd.read_csv(path, usecols=["Date", "Hour", "AQHI", "Places"])
    raw = raw.dropna(subset=["Places"]).copy()
    raw["date"] = pd.to_datetime(raw["Date"].ffill(), format="%Y/%m/%d")
    raw["hour"] = pd.to_numeric(raw["Hour"], errors="raise")
    raw["aqhi"] = pd.to_numeric(raw["AQHI"], errors="raise")
    if not raw["hour"].between(1, 24).all():
        raise ValueError("Expected source hours labeled 1 through 24.")
    selected = raw[raw["Places"].isin(["Mongkok", "Shatin"])]
    paired = selected.pivot(index=["date", "hour"], columns="Places", values="aqhi")
    return paired.sort_index().dropna(subset=["Mongkok", "Shatin"])


def report(paired):
    daily = paired.groupby(level="date").mean()
    difference = daily["Mongkok"] - daily["Shatin"]
    return pd.Series({
        "paired hours": len(paired),
        "calendar days": len(daily),
        "mean hourly AQHI, Mongkok": paired["Mongkok"].mean(),
        "mean hourly AQHI, Shatin": paired["Shatin"].mean(),
        "mean daily difference (Mongkok minus Shatin)": difference.mean(),
        "days with higher mean AQHI in Mongkok": (difference > 0).sum(),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path, help="Prepared CSV with Date, Hour, AQHI, Places")
    parser.add_argument("--paired-output", type=Path, help="Optional paired station series CSV")
    args = parser.parse_args()
    paired = paired_hourly(args.csv)
    if paired.empty:
        raise ValueError("No paired station observations.")
    print(report(paired).round(3).to_string())
    if args.paired_output:
        paired.to_csv(args.paired_output)
