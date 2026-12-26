"""This module loads the KRAFT dataset from the raw directory and writes a short inventory."""

from pathlib import Path

import pandas as pd

from src.config import RAW_DIR, TABLES_DIR

REQUIRED_COLUMNS = [
    "Sido",
    "Sigungu",
    "Beopjeongdong",
    "Exclusive_Area_sqm",
    "YearMonth",
    "Transaction_Price_10k_KRW",
    "Floor",
    "Construction_Year",
]


def list_transaction_files(raw_dir=RAW_DIR):
    """Return the yearly sale files in calendar order."""
    files = sorted(Path(raw_dir).glob("KRAFT_Transactions_*.csv"))
    if not files:
        raise FileNotFoundError(
            "No KRAFT sale files found in {}. "
            "Run the commands from the project folder.".format(raw_dir)
        )
    return files


def read_sale_file(path):
    """Read one yearly sale file and check that the expected columns are present."""
    frame = pd.read_csv(path, encoding="utf-8-sig")
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("{} is missing columns: {}".format(path.name, missing))
    return frame


def load_transactions(raw_dir=RAW_DIR):
    """Read every yearly sale file and stack them into one table."""
    frames = [read_sale_file(path) for path in list_transaction_files(raw_dir)]
    return pd.concat(frames, ignore_index=True)


def inventory_from_sales(sales):
    """Count rows, missing values and prices for each contract year."""
    rows = []
    years = sales["YearMonth"] // 100
    for year, frame in sales.groupby(years, sort=True):
        price = frame["Transaction_Price_10k_KRW"]
        rows.append(
            {
                "file": "KRAFT_Transactions_{}.csv".format(int(year)),
                "rows": len(frame),
                "missing_values": int(frame.isna().sum().sum()),
                "regions": int(frame["Sido"].nunique()),
                "price_min_10k_krw": float(price.min()),
                "price_median_10k_krw": float(price.median()),
                "price_max_10k_krw": float(price.max()),
            }
        )
    return pd.DataFrame(rows)


def save_inventory(inventory, tables_dir=TABLES_DIR):
    """Save the raw-file inventory next to the other result tables."""
    tables_dir = Path(tables_dir)
    tables_dir.mkdir(parents=True, exist_ok=True)
    inventory.to_csv(tables_dir / "raw_inventory.csv", index=False)
