"""
Module that runs the entire project from the dataset.
"""

import ast
import time

from src.config import SAMPLE_PER_YEAR, SEED
from src.data_loader import inventory_from_sales, load_transactions, save_inventory
from src.evaluation import run_models, save_model_outputs
from src.models import MODEL_LABELS
from src.preprocessing import clean_transactions, sample_by_year, save_cleaning_outputs
from src.visualization import make_all_figures

LINE = "=" * 64


def section(title):
    """Print a spaced section title."""
    print()
    print(LINE)
    print("  " + title)
    print(LINE)


def step(number, title):
    """Print one stage heading."""
    print()
    print(LINE)
    print("  {}/4   {}".format(number, title))
    print(LINE)


def block(title):
    """Print an unnumbered heading, in the same style as a stage."""
    print()
    print(LINE)
    print("  " + title)
    print(LINE)


def million_krw(price_10k):
    """Convert the data unit, 10,000 KRW, into million KRW."""
    return price_10k / 100.0


def readable_params(model_name, params_text):
    """Turn the stored settings into a short phrase."""
    if model_name == "median":
        return "reference only"
    if model_name == "linear":
        return "no setting to choose"
    params = ast.literal_eval(params_text)
    if model_name == "ridge":
        return "penalty alpha = {}".format(params["alpha"])
    if model_name == "forest":
        return "{} trees, depth {}, leaf {}".format(
            params["n_estimators"], params["max_depth"], params["min_samples_leaf"]
        )
    if model_name == "xgboost":
        return "{} trees, depth {}, rate {}".format(
            params["n_estimators"], params["max_depth"], params["learning_rate"]
        )
    return params_text


def print_scores(scores, test_median_10k):
    """Print the 2024 comparison so the best model is visible at a glance."""
    test_median = million_krw(test_median_10k)
    print()
    print("  Test year: 2024")
    print("  Median sale price in the 2024 test sample: {:.1f} million KRW".format(test_median))
    print()
    print(
        "  {:<24} {:>8} {:>8} {:>7} {:>8} {:>12}   {}".format(
            "Model", "MAE", "RMSE", "R2", "MAPE", "MAE/median", "Setting"
        )
    )
    print("  " + "-" * 84)

    for _, row in scores.iterrows():
        share = 100.0 * row["mae_10k_krw"] / test_median_10k
        print(
            "  {:<24} {:8.1f} {:8.1f} {:7.2f} {:7.1f}% {:11.1f}%   {}".format(
                row["label"],
                million_krw(row["mae_10k_krw"]),
                million_krw(row["rmse_10k_krw"]),
                row["r2"],
                row["mape_percent"],
                share,
                readable_params(row["model"], str(row["params"])),
            )
        )


def print_best_model(scores, best_name, test_median_10k):
    """Print the 2024 summary of the selected model."""
    best = scores.loc[scores["model"] == best_name].iloc[0]
    baseline = scores.loc[scores["model"] == "median"].iloc[0]
    best_mae = million_krw(best["mae_10k_krw"])
    gain = million_krw(baseline["mae_10k_krw"] - best["mae_10k_krw"])
    share = 100.0 * best["mae_10k_krw"] / test_median_10k

    print()
    print("  {:<22} 🏆 {} 🏆".format("BEST MODEL ON 2024", MODEL_LABELS[best_name]))
    print()
    print(
        "  {:<22} {:.1f} million KRW ({:.1f}% of the median sale price)".format(
            "Average error", best_mae, share
        )
    )
    print("  {:<22} {:.1f}%".format("MAPE", best["mape_percent"]))
    print("  {:<22} {:.1f} million KRW smaller".format("Versus baseline", gain))
    print()
    print("  Note: the median baseline always predicts the training median price.")
    print("  It is a reference, not one of the four models.")


def print_error_breakdown(result):
    """Show where the selected model is closer to, or farther from, the price."""
    print()
    print("  ERROR OF THE BEST MODEL BY 2024 PRICE BAND")
    print()
    print("  The 2024 test sales are split into four groups, from the cheapest prices to the dearest.")
    print()
    print("  {:<20} {:>8} {:>10} {:>8}".format("Band", "Sales", "MAE", "MAPE"))
    print("  " + "-" * 50)
    band_order = ["cheapest quarter", "lower middle", "upper middle", "dearest quarter"]
    bands = result["by_price_band"].set_index("price_band").loc[band_order].reset_index()
    for _, row in bands.iterrows():
        print(
            "  {:<20} {:8,} {:10.1f} {:7.1f}%".format(
                row["price_band"],
                int(row["sales"]),
                million_krw(row["mae_10k_krw"]),
                row["mape_percent"],
            )
        )

    print()
    print("  ERROR OF THE BEST MODEL BY REGION")
    print()
    print("  Sales are the 2024 test sales in the sample. MAE and MAPE are those of the best model.")
    print()
    print("  {:<12} {:>8} {:>10} {:>8}".format("Region", "Sales", "MAE", "MAPE"))
    print("  " + "-" * 42)
    ordered = result["by_region"].sort_values("region_en")
    for _, row in ordered.iterrows():
        print(
            "  {:<12} {:8,} {:10.1f} {:7.1f}%".format(
                row["region_en"],
                int(row["sales"]),
                million_krw(row["mae_10k_krw"]),
                row["mape_percent"],
            )
        )


def main():
    start = time.time()

    section("Apartment sale prices in South Korea")
    print()
    print("  Question")
    print()
    print("  Can apartment sale prices in South Korea be predicted")
    print("  using property characteristics and location, and which")
    print("  model provides the most accurate predictions for 2024?")
    print()
    print("  Training years     2015-2023")
    print("  Settings chosen on 2023")
    print("  Test year          2024")
    print("  Sample             {:,} sales per year".format(SAMPLE_PER_YEAR))
    print("  Seed               {}".format(SEED))

    step(1, "Reading the sale files")
    sales = load_transactions()
    inventory = inventory_from_sales(sales)
    save_inventory(inventory)
    print()
    print("  Prices are in million Korean won.")
    print()
    print(
        "  {:<6} {:>10} {:>12} {:>14} {:>12}".format(
            "Year", "Sales", "Min price", "Median price", "Max price"
        )
    )
    print("  " + "-" * 58)
    for _, row in inventory.iterrows():
        year = str(row["file"]).replace("KRAFT_Transactions_", "").replace(".csv", "")
        print(
            "  {:<6} {:>10,} {:12.1f} {:14.1f} {:12.1f}".format(
                year,
                int(row["rows"]),
                million_krw(row["price_min_10k_krw"]),
                million_krw(row["price_median_10k_krw"]),
                million_krw(row["price_max_10k_krw"]),
            )
        )
    print()
    print("  Total sales       {:>9,}".format(int(inventory["rows"].sum())))
    print("  Missing values    {:>9,}".format(int(inventory["missing_values"].sum())))
    print("  Regions           {:>9}".format(int(inventory["regions"].max())))

    step(2, "Cleaning and sampling")
    cleaned, report = clean_transactions(sales)
    sample = sample_by_year(cleaned)
    save_cleaning_outputs(cleaned, sample, report)
    print()
    print("  Sales kept                  {:>9,}".format(report["rows_out"]))
    print("  Negative ages set to 0      {:>9,}".format(report["negative_age_set_to_zero"]))
    print("  Modelling sample            {:>9,}".format(len(sample)))
    print()
    print("  Note: the same sample is used for every model.")

    step(3, "Comparing the models")
    result = run_models(sample)
    save_model_outputs(result)
    test_median_10k = float(result["test"]["Transaction_Price_10k_KRW"].median())
    print_scores(result["scores"], test_median_10k)

    step(4, "Results of the best model")
    print_best_model(result["scores"], result["best_name"], test_median_10k)
    print_error_breakdown(result)

    make_all_figures(sample)
    elapsed = time.time() - start
    block("As a notice")
    print()
    print("  The code ran for {:.0f} seconds.".format(elapsed))
    print("  The scores were written in results/tables/.")
    print("  The figures were written in results/figures/.")
    print()


if __name__ == "__main__":
    main()
