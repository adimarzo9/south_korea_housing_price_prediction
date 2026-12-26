# KRAFT Dataset

**KRAFT** (**Korean Residential Apartment Fundamentals and Transactions**) is a nationwide transaction-level dataset of South Korean apartment sales integrated with macro-financial, demographic, educational, housing-market, consumer-sentiment, and economic policy uncertainty indicators.

The dataset covers **January 2015 to December 2024** and includes **5,320,379 apartment sale transactions** across all **17 first-level administrative regions (Sido)** of South Korea. Transaction records are provided as year-specific CSV files to support memory-efficient reuse. The full-period transaction table can be reconstructed by concatenating the annual files.

## Dataset Overview

| Item | Description |
|---|---|
| Dataset name | KRAFT |
| Full name | Korean Residential Apartment Fundamentals and Transactions |
| Version | v1.0 |
| Dataset creators | Sejin Myung; Hyungjoon Kim |
| Release status | Public release on Zenodo |
| DOI | 10.5281/zenodo.21320079 |
| Country | South Korea |
| Coverage period | 2015-01 to 2024-12 |
| Spatial coverage | 17 first-level administrative regions of South Korea |
| Main unit of observation | Apartment sale transaction |
| Number of transaction records | 5,320,379 |
| File format | CSV |
| Character encoding | UTF-8 or UTF-8-SIG |
| Main temporal key | `YearMonth` in `YYYYMM` format |

## Repository Structure

```text
KRAFT_v1.0/
├── README.md
├── LICENSE
├── CITATION.cff
├── Variable_Dictionary.csv
├── Source_Metadata.csv
├── Region_Mapping.csv
├── Validation_Report.csv
├── Preprocessing_Summary.md
└── Data/
    ├── Transactions/
    │   └── By_year/
    │       ├── KRAFT_Transactions_2015.csv
    │       ├── KRAFT_Transactions_2016.csv
    │       ├── KRAFT_Transactions_2017.csv
    │       ├── KRAFT_Transactions_2018.csv
    │       ├── KRAFT_Transactions_2019.csv
    │       ├── KRAFT_Transactions_2020.csv
    │       ├── KRAFT_Transactions_2021.csv
    │       ├── KRAFT_Transactions_2022.csv
    │       ├── KRAFT_Transactions_2023.csv
    │       └── KRAFT_Transactions_2024.csv
    ├── Macroeconomic/
    │   ├── CPI.csv
    │   ├── Exchange_Rate.csv
    │   ├── Interest_Rates.csv
    │   └── M2.csv
    ├── Housing_index/
    │   └── HPI.csv
    ├── Demographic/
    │   ├── Net_Migration_Sido.csv
    │   ├── Population_Density_Sido.csv
    │   ├── Total_Households_Sido.csv
    │   └── Total_Population_Sigungu.csv
    ├── Education/
    │   ├── Education_Monthly_Sigungu.csv
    │   └── Private_Education_Cost_Sigungu.csv
    └── Sentiment/
        ├── CSI_Economy.csv
        ├── CSI_Housing.csv
        ├── CSI_Rate.csv
        └── Policy_Uncertainty.csv
```

## Data Components

### 1. Apartment Transaction Records

The apartment sales transaction records are provided as annual CSV files:

```text
Data/Transactions/By_year/KRAFT_Transactions_YYYY.csv
```

Each annual file follows the same schema and contains transaction-level apartment sales records for the corresponding year. The full-period transaction table can be reconstructed by concatenating the files from 2015 to 2024.

Main variables include:

| Variable | Description |
|---|---|
| `Sido` | First-level administrative region |
| `Sigungu` | Lower-level municipality or district |
| `Beopjeongdong` | Legal neighborhood |
| `Exclusive_Area_sqm` | Exclusive residential area in square meters |
| `YearMonth` | Contract year and month in `YYYYMM` format |
| `Transaction_Price_10k_KRW` | Reported transaction price in 10,000 KRW |
| `Floor` | Apartment floor |
| `Construction_Year` | Construction or scheduled-completion year |

### 2. Macro-Financial Indicators

```text
Data/Macroeconomic/
```

| File | Description |
|---|---|
| `CPI.csv` | Consumer Price Index, 2020=100 |
| `M2.csv` | M2 money supply, average balance, seasonally adjusted series |
| `Exchange_Rate.csv` | KRW/USD exchange rate |
| `Interest_Rates.csv` | Bank of Korea base rate and lending interest rates |

### 3. Housing Price Index

```text
Data/Housing_index/HPI.csv
```

This file contains the apartment housing price index by Sido. The released variable `HPI_2021_06_100` uses June 2021 as the base month.

### 4. Demographic Indicators

```text
Data/Demographic/
```

| File | Description |
|---|---|
| `Net_Migration_Sido.csv` | Monthly net migration by Sido |
| `Population_Density_Sido.csv` | Population density by Sido |
| `Total_Households_Sido.csv` | Total households by Sido |
| `Total_Population_Sigungu.csv` | Total population by Sido and Sigungu |

### 5. Education Indicators

```text
Data/Education/
```

| File | Description |
|---|---|
| `Education_Monthly_Sigungu.csv` | Monthly counts of operating schools by school type and Sigungu |
| `Private_Education_Cost_Sigungu.csv` | Annual private education expenditure mapped to Sigungu-level records |

School counts were constructed using school opening and closure dates. Schools were counted through the month of closure.

### 6. Sentiment and Economic Policy Uncertainty Indicators

```text
Data/Sentiment/
```

| File | Description |
|---|---|
| `CSI_Economy.csv` | Consumer Survey Index for future economic outlook |
| `CSI_Housing.csv` | Consumer Survey Index for housing-price outlook |
| `CSI_Rate.csv` | Consumer Survey Index for interest-rate outlook |
| `Policy_Uncertainty.csv` | Korean Economic Policy Uncertainty Index |

## Metadata and Documentation Files

| File | Description |
|---|---|
| `Variable_Dictionary.csv` | Variable-level descriptions, units, data types, temporal resolution, spatial resolution, source variables, and missing-value notes |
| `Source_Metadata.csv` | Source institutions, source datasets, URLs, original variables, released variables, processing summaries, and usage notes |
| `Region_Mapping.csv` | Administrative-region name changes, transfer cases, hierarchy completion rules, and standardization decisions |
| `Validation_Report.csv` | Quality-control checks for file completeness, temporal coverage, regional coverage, missing values, duplicate rows, value ranges, and metadata consistency |
| `Preprocessing_Summary.md` | Summary of data collection and preprocessing procedures |
| `CITATION.cff` | Citation metadata |
| `LICENSE` | Dataset license and source-data notice |

## Date Format

All released files use `YearMonth` as the main temporal key.

```text
YYYYMM
```

Examples:

| YearMonth | Meaning |
|---|---|
| `201501` | January 2015 |
| `202412` | December 2024 |

Annual variables are represented using year-end `YearMonth` values where appropriate, such as `201512`, `201612`, ..., `202412`.

## Administrative Region Notes

The released dataset retains Korean administrative names in the `Sido`, `Sigungu`, and `Beopjeongdong` fields to preserve compatibility with the original Korean public data sources.

Administrative-region labels were standardized to improve longitudinal consistency and cross-source integration. Major standardization cases are documented in `Region_Mapping.csv`, including:

- Incheon Nam-gu and Michuhol-gu standardization.
- Hwaseong-related label harmonization.
- Gunwi-gun administrative-boundary and region-type treatment.
- Consistent lower-level district labeling for Sejong Special Self-Governing City.

Users conducting historical administrative-boundary analyses should consult `Region_Mapping.csv`.

## Data Sources

KRAFT was constructed from public or official data sources, including:

| Category | Main source |
|---|---|
| Apartment sales transactions | Ministry of Land, Infrastructure and Transport Actual Transaction Price Disclosure System |
| Exchange rate, interest rates, M2, HPI, CSI | Bank of Korea Economic Statistics System |
| CPI, population, households, migration, private education expenditure | Ministry of Data and Statistics / Korean Statistical Information Service |
| School information | Schoolinfo / Korea Education and Research Information Service |
| Economic policy uncertainty | Economic Policy Uncertainty database |

Detailed source information is provided in `Source_Metadata.csv`.

## Preprocessing Summary

The main preprocessing steps included:

1. Collecting apartment sales transaction records for all regions from January 2015 to December 2024.
2. Removing canceled transaction records.
3. Splitting address fields into `Sido`, `Sigungu`, and `Beopjeongdong`.
4. Removing exact duplicate transaction records.
5. Standardizing administrative-region labels.
6. Converting time indices to `YearMonth`.
7. Translating released variable names into English.
8. Aligning auxiliary indicators by month, year, Sido, or Sigungu depending on the source resolution.
9. Validating file completeness, temporal coverage, regional coverage, missing values, duplicate rows, and plausible value ranges.

Detailed preprocessing information is provided in `Preprocessing_Summary.md`.

## Validation

The released dataset was validated using the checks summarized in `Validation_Report.csv`. The validation checks include:

- Required file and folder existence.
- CSV readability.
- Column consistency across annual transaction files.
- Transaction row counts.
- Temporal coverage.
- 17-Sido regional coverage.
- Missing-value checks.
- Duplicate-row checks.
- Positive transaction price and area checks.
- Plausible construction-year checks.
- Macro-financial, housing-index, demographic, education, sentiment, and uncertainty value range checks.
- Variable dictionary and source metadata coverage.

## Usage Example

The annual transaction files can be concatenated in Python as follows:

```python
from pathlib import Path
import pandas as pd

data_dir = Path("Data/Transactions/By_year")
files = sorted(data_dir.glob("KRAFT_Transactions_*.csv"))

transactions = pd.concat(
    [pd.read_csv(file, encoding="utf-8-sig") for file in files],
    ignore_index=True
)

print(transactions.shape)
print(transactions["YearMonth"].min(), transactions["YearMonth"].max())
```

Auxiliary indicators can be merged using common keys such as `YearMonth`, `Sido`, and `Sigungu`, depending on the file.

## Education Indicator Join Notes

The transaction files may preserve general-gu-level labels such as `용인시 수지구`, `수원시 영통구`, and `창원시 의창구`, while the education indicators are aggregated at the corresponding parent-city level (`용인시`, `수원시`, and `창원시`). Users should retain the original `Sigungu` and create a separate parent-city join key before merging.

The accompanying code repository provides:

- `KRAFT_example_education_join.py` for monthly school-count indicators.
- `KRAFT_example_private_education_join.py` for annual private-education expenditure indicators.
- `kraft_region_join.py` containing the reusable parent-city normalization function.

Annual private-education observations use year-end `YearMonth` values as annual indexing conventions. They should be aligned by calendar year rather than interpreted as observations specific to December.

## License

The KRAFT dataset compilation, including the harmonized dataset structure, metadata, preprocessing documentation, validation report, and other original documentation created for this release, is made available under the Creative Commons Attribution 4.0 International License (CC BY 4.0), unless otherwise noted.

The original source data remain subject to the terms and conditions of the respective source institutions. Users should review `Source_Metadata.csv` and acknowledge the original source institutions when reusing the dataset.

See `LICENSE` for details.

## Citation

If you use this dataset, please cite KRAFT and the associated paper when available.

Recommended citation:

```text
Myung, S., & Kim, H. J. (2026). KRAFT: Korean Residential Apartment Fundamentals and Transactions (Version 1.0). Zenodo. https://doi.org/10.5281/zenodo.21320079
```

The dataset is archived on Zenodo at https://doi.org/10.5281/zenodo.21320079.

## Dataset Creators

- Sejin Myung
- Hyungjoon Kim (corresponding author)

## Contact

For questions about the dataset, contact:

```text
Hyungjoon Kim
Department of Computer Engineering
Changwon National University
Email: hyungjoon@changwon.ac.kr
```

## Version History

| Version | Date | Description |
|---|---|---|
| v1.0 | 2026-07-12 | Initial public release on Zenodo |
