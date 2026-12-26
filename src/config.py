"""This module contains the paths and fixed settings used by every stage of the project."""

from pathlib import Path

# Project root is the folder that contains main.py, not the src folder.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_ROOT / "data" / "data_raw" / "KRAFT" / "sales"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
RESULTS_DIR = PROJECT_ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
TABLES_DIR = RESULTS_DIR / "tables"

# Same seed everywhere, so a second run gives the same sample and the same forests.
SEED = 42

# The approved proposal trains on 2015-2023 and tests on 2024.
TRAIN_YEARS = list(range(2015, 2024))
TEST_YEAR = 2024
# 2023 is held out inside the training period to choose hyperparameters.
# 2024 is never used for that choice.
FIT_YEARS = list(range(2015, 2023))
VALID_YEAR = 2023

# The same yearly sample is used for every model, so the comparison stays fair.
# 10,000 sales per year keeps a full run short on a laptop.
SAMPLE_PER_YEAR = 10000

TARGET = "Transaction_Price_10k_KRW"
NUMERIC_FEATURES = ["Exclusive_Area_sqm", "Floor", "building_age"]
REGION_FEATURE = "Sido"

# English labels are used in figures because they do not depend on a Korean font.
SIDO_ENGLISH = {
    "서울특별시": "Seoul",
    "부산광역시": "Busan",
    "대구광역시": "Daegu",
    "인천광역시": "Incheon",
    "광주광역시": "Gwangju",
    "대전광역시": "Daejeon",
    "울산광역시": "Ulsan",
    "세종특별자치시": "Sejong",
    "경기도": "Gyeonggi",
    "강원특별자치도": "Gangwon",
    "충청북도": "Chungbuk",
    "충청남도": "Chungnam",
    "전북특별자치도": "Jeonbuk",
    "전라남도": "Jeonnam",
    "경상북도": "Gyeongbuk",
    "경상남도": "Gyeongnam",
    "제주특별자치도": "Jeju",
}
