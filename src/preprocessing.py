"""This module clean the data and generate the sample used by every model."""

from pathlib import Path

import pandas as pd

from src.config import (
    PROCESSED_DIR,
    SAMPLE_PER_YEAR,
    SEED,
    SIDO_ENGLISH,
    TABLES_DIR,
)


def add_contract_fields(sales):
    """Add the contract year and the building age used as a model feature."""
    cleaned = sales.copy()
    cleaned["contract_year"] = cleaned["YearMonth"] // 100
    # Age is the contract year minus the construction year.
    # A negative age means a scheduled completion after the contract month.
    cleaned["building_age"] = cleaned["contract_year"] - cleaned["Construction_Year"]
    cleaned["region_en"] = cleaned["Sido"].map(SIDO_ENGLISH)
    return cleaned


def clean_transactions(sales):
    """
    Apply the cleaning rules and return the cleaned table plus a report.

    The released files already have no missing values. The rules below only
    handle cases that the dictionary itself flags, plus impossible prices.
    Price outliers are kept: they are reported sales, and dropping them
    would change the question.
    """
    report = {"rows_in": int(len(sales))}
    cleaned = add_contract_fields(sales)

    report["missing_values"] = int(cleaned.isna().sum().sum())
    report["unmapped_regions"] = int(cleaned["region_en"].isna().sum())
    if report["unmapped_regions"]:
        raise ValueError("Some regions are missing from the English name list.")

    positive = (cleaned["Transaction_Price_10k_KRW"] > 0) & (cleaned["Exclusive_Area_sqm"] > 0)
    report["non_positive_price_or_area"] = int((~positive).sum())
    cleaned = cleaned.loc[positive].copy()

    # The data dictionary says a construction year after the contract year
    # can occur for a sale before completion. Age is set to 0 in that case.
    negative_age = cleaned["building_age"] < 0
    report["negative_age_set_to_zero"] = int(negative_age.sum())
    cleaned.loc[negative_age, "building_age"] = 0

    report["basement_or_zero_floor"] = int((cleaned["Floor"] <= 0).sum())
    report["rows_out"] = int(len(cleaned))
    report["regions"] = int(cleaned["Sido"].nunique())
    return cleaned, report


def sample_by_year(cleaned, sample_per_year=SAMPLE_PER_YEAR, seed=SEED):
    """
    Draw the same number of sales in each year.

    The draw is sorted first so that the sample does not depend on the
    order in which the yearly files were read.
    """
    ordered = cleaned.sort_values(
        ["YearMonth", "Sido", "Sigungu", "Beopjeongdong", "Transaction_Price_10k_KRW", "Exclusive_Area_sqm"]
    )
    parts = []
    for year, group in ordered.groupby("contract_year", sort=True):
        take = min(sample_per_year, len(group))
        parts.append(group.sample(n=take, random_state=seed))
    sample = pd.concat(parts, ignore_index=True)
    sample = sample.sort_values(["YearMonth", "Sido", "Transaction_Price_10k_KRW"]).reset_index(drop=True)
    return sample


def save_cleaning_outputs(cleaned, sample, report, processed_dir=PROCESSED_DIR, tables_dir=TABLES_DIR):
    """Write the cleaned sample and the cleaning counts."""
    processed_dir = Path(processed_dir)
    tables_dir = Path(tables_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)

    sample_path = processed_dir / "transactions_sample.csv"
    sample.to_csv(sample_path, index=False)

    report_frame = pd.DataFrame(
        [{"item": key, "value": value} for key, value in report.items()]
    )
    report_path = tables_dir / "cleaning_report.csv"
    report_frame.to_csv(report_path, index=False)

    yearly = (
        cleaned.groupby("contract_year")
        .agg(
            sales=("Transaction_Price_10k_KRW", "size"),
            median_price_10k_krw=("Transaction_Price_10k_KRW", "median"),
        )
        .reset_index()
    )
    yearly_path = tables_dir / "yearly_price_summary.csv"
    yearly.to_csv(yearly_path, index=False)

    regional = (
        cleaned.groupby(["Sido", "region_en"])
        .agg(
            sales=("Transaction_Price_10k_KRW", "size"),
            median_price_10k_krw=("Transaction_Price_10k_KRW", "median"),
        )
        .reset_index()
        .sort_values("median_price_10k_krw", ascending=False)
    )
    regional_path = tables_dir / "regional_price_summary.csv"
    regional.to_csv(regional_path, index=False)
