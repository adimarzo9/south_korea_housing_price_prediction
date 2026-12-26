"""This modules generates all figures of the project."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.config import FIGURES_DIR, TABLES_DIR, TARGET
from src.models import MODEL_LABELS


def _save(fig, figures_dir, name):
    """Write one figure and close it, so a full run does not keep every plot in memory."""
    figures_dir = Path(figures_dir)
    figures_dir.mkdir(parents=True, exist_ok=True)
    path = figures_dir / name
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def plot_yearly_median(yearly, figures_dir=FIGURES_DIR):
    """Median sale price by contract year, in million KRW."""
    fig, ax = plt.subplots(figsize=(8, 4.5))
    price_million = yearly["median_price_10k_krw"] / 100.0
    ax.plot(yearly["contract_year"], price_million, marker="o")
    ax.set_xlabel("Contract year")
    ax.set_ylabel("Median price (million KRW)")
    ax.set_title("Median apartment sale price by year")
    ax.grid(True, alpha=0.3)
    return _save(fig, figures_dir, "median_price_by_year.png")


def plot_regional_median(regional, figures_dir=FIGURES_DIR):
    """Median sale price by region, 2015-2024."""
    ordered = regional.sort_values("median_price_10k_krw")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(ordered["region_en"], ordered["median_price_10k_krw"] / 100.0)
    ax.set_xlabel("Median price (million KRW)")
    ax.set_title("Median apartment sale price by region")
    return _save(fig, figures_dir, "median_price_by_region.png")


def plot_area_vs_price(sample, figures_dir=FIGURES_DIR):
    """Sale price against exclusive area, on the modelling sample."""
    fig, ax = plt.subplots(figsize=(7, 5))
    area = sample["Exclusive_Area_sqm"]
    price = sample[TARGET] / 100.0
    ax.scatter(area, price, s=6, alpha=0.25)
    # Keep the cloud readable. The models are still scored on every sampled sale.
    ax.set_ylim(0, float(np.nanpercentile(price, 99)))
    ax.set_xlabel("Exclusive area (square metres)")
    ax.set_ylabel("Sale price (million KRW)")
    ax.set_title("Sale price and floor area (price axis to the 99th percentile)")
    return _save(fig, figures_dir, "price_vs_area.png")


def plot_model_scores(scores, figures_dir=FIGURES_DIR):
    """2024 MAE of the reference line and of the four models."""
    ordered = scores.copy()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(ordered["label"], ordered["mae_10k_krw"] / 100.0)
    ax.set_ylabel("MAE on 2024 (million KRW)")
    ax.set_title("Prediction error on the 2024 test sales")
    ax.tick_params(axis="x", rotation=20)
    return _save(fig, figures_dir, "mae_by_model_2024.png")


def plot_predicted_vs_actual(predictions, best_name, figures_dir=FIGURES_DIR):
    """Predicted price against the reported 2024 price for the selected model."""
    actual = predictions[TARGET] / 100.0
    predicted = predictions["pred_" + best_name] / 100.0
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(actual, predicted, s=8, alpha=0.3)
    # A few extreme sales would otherwise flatten the rest of the cloud.
    # The scores themselves still use every 2024 sale.
    limit = float(np.nanpercentile(np.concatenate([actual, predicted]), 99))
    ax.plot([0, limit], [0, limit], color="black", linewidth=1)
    ax.set_xlim(0, limit)
    ax.set_ylim(0, limit)
    ax.set_xlabel("Reported price (million KRW)")
    ax.set_ylabel("Predicted price (million KRW)")
    ax.set_title("2024 predictions: {} (axes to the 99th percentile)".format(MODEL_LABELS[best_name]))
    return _save(fig, figures_dir, "predicted_vs_actual_2024.png")


def plot_residuals(predictions, best_name, figures_dir=FIGURES_DIR):
    """Residuals of the selected model on the 2024 sales."""
    residual = (predictions[TARGET] - predictions["pred_" + best_name]) / 100.0
    fig, ax = plt.subplots(figsize=(7, 4.5))
    # A few underpredictions of very expensive sales otherwise stretch the axis
    # to about 14,000 and hide the main distribution. The scores still use every sale.
    ax.hist(residual, bins=40, range=(-1000, 1500))
    ax.set_xlim(-1000, 1500)
    ax.set_xlabel("Residual (million KRW)")
    ax.set_ylabel("Number of sales")
    ax.set_title("2024 residuals: {} (axis from -1000 to 1500)".format(MODEL_LABELS[best_name]))
    return _save(fig, figures_dir, "residuals_2024.png")


def make_all_figures(sample, tables_dir=TABLES_DIR, figures_dir=FIGURES_DIR):
    """Read the saved tables and write every figure."""
    tables_dir = Path(tables_dir)
    yearly = pd.read_csv(tables_dir / "yearly_price_summary.csv")
    regional = pd.read_csv(tables_dir / "regional_price_summary.csv")
    scores = pd.read_csv(tables_dir / "model_scores_2024.csv")
    predictions = pd.read_csv(tables_dir / "test_predictions_2024.csv")
    best_name = pd.read_csv(tables_dir / "best_model.csv").iloc[0]["best_model"]

    paths = [
        plot_yearly_median(yearly, figures_dir),
        plot_regional_median(regional, figures_dir),
        plot_area_vs_price(sample, figures_dir),
        plot_model_scores(scores, figures_dir),
        plot_predicted_vs_actual(predictions, best_name, figures_dir),
        plot_residuals(predictions, best_name, figures_dir),
    ]
    return paths
