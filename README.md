# Predicting South Korean apartment sale prices

Link to my capstone project video : [https://youtu.be/eGtN-VIWwbk](https://youtu.be/eGtN-VIWwbk)

This repository predicts apartment sale prices from property characteristics and region. It compares four models: linear regression, Ridge regression, random forest and XGBoost. The models are trained on 2015-2023 and tested on 2024.

## Setup and Usage Instructions

### Prerequisites
- Python 3.9 or later
- pip

### Installation

From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

This creates a clean environment and installs only the packages used by `main.py`: pandas, numpy, matplotlib, scikit-learn and xgboost. 

### Project Structure

```text
Capstone_Project_ADA/
├── README.md                              # Setup and usage instructions
├── requirements.txt                       # Python packages
├── .gitignore
├── main.py                                # Module which runs the entire code
├── paper.pdf                              # Research paper
├── src/                                   # Source code modules
│   ├── __init__.py
│   ├── config.py                          # Paths, seed, years and features
│   ├── data_loader.py                     # Read the yearly sale files
│   ├── preprocessing.py                   # Clean the sales and draw the sample
│   ├── models.py                          # The four models and the baseline
│   ├── evaluation.py                      # Compare the models
│   └── visualization.py                   # Generates the figures
├── notebooks/                             # One notebook per stage
│   ├── 01_read_data.ipynb
│   ├── 02_clean.ipynb
│   ├── 03_model.ipynb
│   └── 04_figures.ipynb
├── data/
│   ├── data_raw/
│   │   └── KRAFT/                         # Original KRAFT files
│   └── processed/                         # Modelling sample, written by the code
└── results/
    ├── tables/
    └── figures/
```

### Running the Project

1. **Ensure you are in the project folder:**
   ```bash
   cd Capstone_Project_ADA
   ```

2. **Verify the sale files exist:**
   ```bash
   ls data/data_raw/KRAFT/sales
   ```

3. **Run the main script:**
   ```bash
   python main.py
   ```

The four notebooks do the same work as [main.py](http://main.py) one stage at a time. Open them from this folder and run each one from top to bottom:

1. `notebooks/01_read_data.ipynb` — read the yearly sale files
2. `notebooks/02_clean.ipynb` — clean and sample the data
3. `notebooks/03_model.ipynb` — fit and score the models
4. `notebooks/04_figures.ipynb` — write the figures

## Data

The sales come from KRAFT (Myung and Kim, 2026). The files included in this repository are the Zenodo release, version 2, DOI [10.5281/zenodo.21320773](https://zenodo.org/records/21320773), licence CC BY 4.0. The yearly sale files are already in `data/data_raw/KRAFT/ventes/`.

The `data/` folder holds both stages of the data:

- `data/data_raw/` holds the original KRAFT release. The code reads these files and does not modify them.
- `data/processed/` holds the modelling sample written by the code: 10,000 sales per year, drawn with seed 42.

**Dataset features:**


The models use four inputs: area, floor, building age and region (`Sido`). Building age is the contract year minus the construction year. A negative age is set to 0. Price outliers are kept. The other KRAFT tables, including the housing price index, stay with the dataset and are not used as predictors.

The released sale files contain 5,320,379 rows. All of them are read and cleaned. Each year then contributes 10,000 sales, so that every model is scored on the same sales and a full run stays short. The draw is written to `data/processed/transactions_sample.csv` when the code runs.

## Models

The project compares four models:

1. **Linear regression** — ordinary least squares, the first model because the target is a price
2. **Ridge regression** — the same linear model, with a penalty on the coefficients
3. **Random forest** — many regression trees, whose predictions are averaged
4. **XGBoost** — trees added one after another, each one correcting the errors left by the previous trees

Hyperparameters are chosen by the lowest MAE on 2023, using 2015-2022 for fitting. The chosen model is then refit on 2015-2023 and scored once on 2024. The 2024 sales are not used to choose the settings. A median baseline is reported as a reference. It is not one of the four models.

MAE and RMSE are saved in units of 10,000 KRW. The terminal shows them in million KRW. R-squared and MAPE are reported as well. The best model is the one with the lowest 2024 MAE.

## Results

All results are saved in the `results/` directory:

- `results/tables/` 
- `results/figures/` 

## Troubleshooting

If a package is missing

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```


## Notes

- The sample and the forests use seed 42, so a second run gives the same sales and the same scores

## Declaration of tools used :

- Generative AI tools were used as supporting tools during the preparation of this project.
- Grok was used to assist with the programming work, particularly for debugging, code organisation, improving code efficiency and optimisation. The code was reviewed, tested and adapted as necessary by me.
- ChatGPT was used to assist with the writing process, mainly to reformulate sentences and improve the clarity and readability of the text, as well as to correct spelling and grammatical errors. It was also used to obtain assistance with the formatting and layout of the document in Overleaf.
