# Preprocessing Summary

## 1. Overview

This document summarizes the data collection and preprocessing procedures used to construct the **KRAFT Dataset v1.0**. KRAFT, the **Korean Residential Apartment Fundamentals and Transactions** dataset, integrates South Korean apartment sales transaction records from 2015 to 2024 with macro-financial, demographic, educational, housing-market, consumer-sentiment, and economic policy uncertainty indicators.

All released files were standardized to use machine-readable CSV format, consistent English variable names, and a common temporal key, `YearMonth`, in `YYYYMM` format. Korean administrative-region names were retained in the released data to preserve compatibility with the original Korean public data sources.

## 2. General Preprocessing Rules

The following general rules were applied across the released dataset:

1. All released data files were stored in CSV format.
2. Time variables were standardized to `YearMonth` in `YYYYMM` format.
3. Monthly variables were represented using the corresponding year and month.
4. Annual variables were retained at their original annual frequency and represented using year-end `YearMonth` values where appropriate.
5. Variable names were translated into English and documented in `Variable_Dictionary.csv`.
6. Source information, original variables, collection periods, released variables, and source-specific usage notes were documented in `Source_Metadata.csv`.
7. Korean administrative-region names were retained in the `Sido`, `Sigungu`, and `Beopjeongdong` columns.
8. Administrative-region name changes, boundary transfers, and standardization rules were documented in `Region_Mapping.csv`.
9. The released dataset was checked for file completeness, temporal coverage, regional coverage, missing values, duplicate rows, plausible value ranges, and metadata consistency. The validation results are summarized in `Validation_Report.csv`.

## 3. Apartment Transaction Data

Apartment sales transaction records were collected from the Ministry of Land, Infrastructure and Transport (MOLIT) Actual Transaction Price Disclosure System. Records were collected for all available first-level administrative regions, lower-level administrative districts, legal neighborhoods, and area categories from January 2015 to December 2024.

The transaction data were preprocessed as follows:

1. Canceled transactions were excluded from the released dataset.
2. Address fields were split into `Sido`, `Sigungu`, and `Beopjeongdong`.
3. The contract year and month were converted into `YearMonth`.
4. Exact duplicate transaction records were removed.
5. Administrative-region names were standardized for longitudinal consistency and cross-source integration.
6. The cleaned transaction records were separated into year-specific CSV files from 2015 to 2024.

The released transaction data are stored as annual files:

```text
Data/Transactions/By_year/KRAFT_Transactions_YYYY.csv
```

The full-period transaction table can be reconstructed by concatenating the annual files from 2015 to 2024.

For Sejong Special Self-Governing City, the lower-level district field was filled consistently to support joins with Sigungu-level auxiliary tables.

Some transaction records may have a `Construction_Year` later than the contract year. These records were retained because they correspond to pre-completion or scheduled-completion apartment transactions in the source data.

## 4. Macro-Financial Indicators

Macro-financial indicators were collected from the Bank of Korea Economic Statistics System (ECOS) and the Korean Statistical Information Service (KOSIS).

The released macro-financial files include:

```text
Data/Macroeconomic/CPI.csv
Data/Macroeconomic/M2.csv
Data/Macroeconomic/Exchange_Rate.csv
Data/Macroeconomic/Interest_Rates.csv
```

The preprocessing steps were as follows:

1. Exchange-rate, interest-rate, M2, and CPI series were collected for January 2015 to December 2024.
2. All time indices were converted to `YearMonth`.
3. Interest-rate variables were expressed as annual percentage rates.
4. M2 was released in billion KRW.
5. CPI was released using 2020=100 as the base.

## 5. Housing Price Index

The apartment housing price index was collected from housing price trend statistics and standardized to support comparison with the transaction data.

The released file is:

```text
Data/Housing_index/HPI.csv
```

The preprocessing steps were as follows:

1. Monthly apartment housing price index values were collected for January 2015 to December 2024.
2. The time index was converted to `YearMonth`.
3. Region names were mapped to the standardized `Sido` labels used in the transaction data.
4. The released variable `HPI_2021_06_100` uses June 2021 as the base month.

## 6. Demographic Indicators

Demographic indicators were collected from official statistical sources, including KOSIS and the Ministry of Data and Statistics.

The released demographic files include:

```text
Data/Demographic/Net_Migration_Sido.csv
Data/Demographic/Population_Density_Sido.csv
Data/Demographic/Total_Households_Sido.csv
Data/Demographic/Total_Population_Sigungu.csv
```

The preprocessing steps were as follows:

1. Population density, total households, total population, and net migration data were collected for the available spatial and temporal units.
2. Time fields were standardized to `YearMonth` or annual year-end keys where appropriate.
3. `Sido` and `Sigungu` names were cleaned and standardized.
4. Sido-level indicators were released by first-level administrative region where appropriate.
5. Sigungu-level population data were released in long format using `Sido` and `Sigungu`.

Net migration values may be negative because they represent net population inflows or outflows.

## 7. Education Indicators

Education-related indicators were collected from Schoolinfo and official private education expenditure statistics.

The released education files include:

```text
Data/Education/Education_Monthly_Sigungu.csv
Data/Education/Private_Education_Cost_Sigungu.csv
```

### 7.1 Monthly School Counts

School basic information was collected from Schoolinfo. Monthly school counts were generated by identifying whether each school was operating in each month.

The preprocessing steps were as follows:

1. School opening dates and closure dates were used to determine whether a school was operating in each month.
2. Schools were counted through the month of closure.
3. Monthly counts were aggregated by `YearMonth`, `Sido`, `Sigungu`, and school type.
4. School types were released as separate count variables, including elementary, middle, high, special, various, and other schools.
5. Administrative-region names were standardized to support merging with transaction and demographic data.

### 7.2 Private Education Expenditure

Private education expenditure data were collected from official private education expenditure statistics.

The preprocessing steps were as follows:

1. Annual private education expenditure values were collected for the available region-type categories.
2. Original region-type categories were mapped to Sigungu-level records.
3. The released time key was represented using year-end `YearMonth` values.
4. The released expenditure variable, `Private_Education_Expense_10k_KRW`, is expressed in 10,000 KRW.
5. Administrative-boundary and region-classification cases were handled according to the policy documented in `Region_Mapping.csv`.

## 8. Sentiment and Economic Policy Uncertainty Indicators

Sentiment indicators were collected from the Bank of Korea Consumer Survey Index series, and the Korean Economic Policy Uncertainty Index was collected from the Economic Policy Uncertainty database.

The released sentiment and uncertainty files include:

```text
Data/Sentiment/CSI_Economy.csv
Data/Sentiment/CSI_Housing.csv
Data/Sentiment/CSI_Rate.csv
Data/Sentiment/Policy_Uncertainty.csv
```

The preprocessing steps were as follows:

1. Consumer Survey Index variables were collected for January 2015 to December 2024.
2. The original regional groups were expanded and mapped to the 17 `Sido` regions to support merging with regional housing and transaction data.
3. CSI time fields were converted to `YearMonth`.
4. The Korean Economic Policy Uncertainty Index was restricted to the January 2015 to December 2024 period.
5. The original EPU date format was converted to `YearMonth`.

## 9. Administrative-Region Standardization

Administrative-region names were standardized to improve longitudinal consistency and facilitate merging across transaction, demographic, education, housing-index, and sentiment files.

The released data retain Korean administrative names in the `Sido`, `Sigungu`, and `Beopjeongdong` columns. Major administrative-region standardization cases are documented in `Region_Mapping.csv`, including name changes, boundary transfers, and source-specific notation differences.

Representative cases include:

1. Standardization of Incheon Nam-gu and Michuhol-gu labels.
2. Harmonization of Hwaseong-related labels.
3. Standardized treatment of Gunwi-gun according to the final administrative-boundary policy.
4. Consistent lower-level district labeling for Sejong Special Self-Governing City.

Users conducting historical administrative-boundary analyses should consult `Region_Mapping.csv`.

## 10. Validation Overview

The released dataset was validated using the checks summarized in `Validation_Report.csv`.

The validation checks include:

1. Required file and folder existence.
2. CSV readability.
3. Column consistency.
4. Transaction row counts.
5. Temporal coverage.
6. Regional coverage across all 17 first-level administrative regions.
7. Missing-value checks.
8. Duplicate-row checks.
9. Positive transaction price and area checks.
10. Plausible construction-year checks.
11. Macro-financial, housing-index, demographic, education, sentiment, and uncertainty value range checks.
12. Variable dictionary coverage.
13. Source metadata coverage.
14. Administrative-region mapping documentation.

These validation checks were designed to confirm that the released files are complete, internally consistent, and suitable for reuse.
