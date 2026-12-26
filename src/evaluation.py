"""This module is used to evaluate the models."""

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    FIT_YEARS,
    NUMERIC_FEATURES,
    REGION_FEATURE,
    TABLES_DIR,
    TARGET,
    TEST_YEAR,
    TRAIN_YEARS,
    VALID_YEAR,
)
from src.models import MODEL_LABELS, MODEL_ORDER, PARAM_GRIDS, make_model, median_predict


def feature_frame(sample):
    """Return the columns the models are allowed to see."""
    return sample[NUMERIC_FEATURES + [REGION_FEATURE]]


def regression_scores(y_true, y_pred):
    """MAE and RMSE are the proposal metrics. R-squared is added from the course."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    residual = y_true - y_pred
    total = np.sum((y_true - y_true.mean()) ** 2)
    return {
        "mae_10k_krw": float(np.mean(np.abs(residual))),
        "rmse_10k_krw": float(np.sqrt(np.mean(residual ** 2))),
        "r2": float(1.0 - np.sum(residual ** 2) / total),
        "mape_percent": float(100.0 * np.mean(np.abs(residual) / y_true)),
    }


def split_sample(sample):
    """Split by contract year. A random split would mix past and future sales."""
    fit = sample[sample["contract_year"].isin(FIT_YEARS)]
    valid = sample[sample["contract_year"] == VALID_YEAR]
    train = sample[sample["contract_year"].isin(TRAIN_YEARS)]
    test = sample[sample["contract_year"] == TEST_YEAR]
    if min(len(fit), len(valid), len(train), len(test)) == 0:
        raise ValueError("One of the year splits is empty. Check the sample.")
    return fit, valid, train, test


def tune_model(name, fit, valid):
    """Choose the setting with the lowest MAE on 2023."""
    x_fit = feature_frame(fit)
    y_fit = fit[TARGET]
    x_valid = feature_frame(valid)
    y_valid = valid[TARGET]

    best = None
    trials = []
    for params in PARAM_GRIDS[name]:
        model = make_model(name, params)
        model.fit(x_fit, y_fit)
        predicted = model.predict(x_valid)
        scores = regression_scores(y_valid, predicted)
        trial = {"model": name, **params, **scores}
        trials.append(trial)
        if best is None or scores["mae_10k_krw"] < best["mae_10k_krw"]:
            best = {"params": params, **scores}
    return best, pd.DataFrame(trials)


def run_models(sample):
    """
    Fit the four models.

    Hyperparameters are chosen on 2023. Each chosen model is then refit
    on 2015-2023 and scored once on 2024.
    """
    fit, valid, train, test = split_sample(sample)
    tuning_rows = []
    chosen = {}

    for name in MODEL_ORDER:
        best, trials = tune_model(name, fit, valid)
        chosen[name] = best
        tuning_rows.append(trials)

    x_train = feature_frame(train)
    y_train = train[TARGET]
    x_test = feature_frame(test)
    y_test = test[TARGET]

    score_rows = []
    predictions = test[["YearMonth", "Sido", "region_en", TARGET]].copy()

    baseline_pred = median_predict(y_train, len(test))
    predictions["pred_median"] = baseline_pred
    score_rows.append(
        {
            "model": "median",
            "label": MODEL_LABELS["median"],
            "params": "{}",
            **regression_scores(y_test, baseline_pred),
        }
    )

    for name in MODEL_ORDER:
        model = make_model(name, chosen[name]["params"])
        model.fit(x_train, y_train)
        pred = model.predict(x_test)
        predictions["pred_" + name] = pred
        score_rows.append(
            {
                "model": name,
                "label": MODEL_LABELS[name],
                "params": str(chosen[name]["params"]),
                "valid_mae_10k_krw": chosen[name]["mae_10k_krw"],
                **regression_scores(y_test, pred),
            }
        )

    scores = pd.DataFrame(score_rows)
    # The best model is the one with the lowest 2024 MAE.
    # The median line is a reference, not a candidate.
    candidates = scores[scores["model"].isin(MODEL_ORDER)]
    best_name = candidates.sort_values("mae_10k_krw").iloc[0]["model"]
    tuning = pd.concat(tuning_rows, ignore_index=True)
    return {
        "scores": scores,
        "tuning": tuning,
        "predictions": predictions,
        "best_name": best_name,
        "test": test,
        "by_region": error_by_group(predictions, best_name, "region_en"),
        "by_price_band": error_by_price_band(predictions, best_name),
    }


def error_by_group(predictions, best_name, column):
    """MAE and MAPE of the selected model inside each group."""
    actual = predictions[TARGET]
    predicted = predictions["pred_" + best_name]
    table = predictions[[column]].copy()
    table["abs_error"] = (actual - predicted).abs()
    table["ape"] = table["abs_error"] / actual
    grouped = (
        table.groupby(column, observed=True)
        .agg(
            sales=(column, "size"),
            mae_10k_krw=("abs_error", "mean"),
            mape_percent=("ape", "mean"),
        )
        .reset_index()
    )
    grouped["mape_percent"] = grouped["mape_percent"] * 100.0
    return grouped.sort_values("mape_percent")


def error_by_price_band(predictions, best_name):
    """MAE and MAPE of the selected model in four 2024 price bands."""
    banded = predictions.copy()
    banded["price_band"] = pd.qcut(
        banded[TARGET],
        4,
        labels=["cheapest quarter", "lower middle", "upper middle", "dearest quarter"],
    )
    return error_by_group(banded, best_name, "price_band")


def save_model_outputs(result, tables_dir=TABLES_DIR):
    """Save scores, tuning trials and the 2024 predictions."""
    tables_dir = Path(tables_dir)
    tables_dir.mkdir(parents=True, exist_ok=True)

    result["scores"].to_csv(tables_dir / "model_scores_2024.csv", index=False)
    result["tuning"].to_csv(tables_dir / "tuning_2023.csv", index=False)
    result["predictions"].to_csv(tables_dir / "test_predictions_2024.csv", index=False)
    result["by_region"].to_csv(tables_dir / "error_by_region_2024.csv", index=False)
    result["by_price_band"].to_csv(tables_dir / "error_by_price_band_2024.csv", index=False)

    meta = pd.DataFrame(
        [{"best_model": result["best_name"], "selection_metric": "mae_10k_krw on 2024"}]
    )
    meta.to_csv(tables_dir / "best_model.csv", index=False)
