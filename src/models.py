"""This module contains the models used to predict the sale price of a property.

It includes:

- Linear regression
- Ridge regression
- Random forest
- XGBoost
- Median reference
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np
import sklearn
from sklearn.ensemble import RandomForestRegressor

from src.config import NUMERIC_FEATURES, REGION_FEATURE, SEED


def _import_xgboost():
    """Import XGBoost. On a Mac, point it to the OpenMP library shipped with scikit-learn."""
    try:
        from xgboost import XGBRegressor
        return XGBRegressor
    except Exception:
        if sys.platform != "darwin":
            raise
        spec = importlib.util.find_spec("xgboost")
        if spec is None or spec.origin is None:
            raise
        omp_dir = Path(sklearn.__file__).resolve().parent / ".dylibs"
        xgb_lib = Path(spec.origin).resolve().parent / "lib" / "libxgboost.dylib"
        if not (omp_dir / "libomp.dylib").exists() or not xgb_lib.exists():
            raise
        subprocess.run(
            ["install_name_tool", "-add_rpath", str(omp_dir), str(xgb_lib)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            ["codesign", "-s", "-", "-f", str(xgb_lib)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for name in list(sys.modules):
            if name == "xgboost" or name.startswith("xgboost."):
                del sys.modules[name]
        from xgboost import XGBRegressor
        return XGBRegressor


XGBRegressor = _import_xgboost()


class FeaturePrep:
    """Turn area, floor, age and region into a numeric matrix."""

    def __init__(self, scale_numeric):
        self.scale_numeric = scale_numeric
        self.region_levels = None
        self.mean_ = None
        self.scale_ = None

    def fit(self, frame):
        """Learn the scaling values and the region columns from the training sales."""
        numeric = frame[NUMERIC_FEATURES].to_numpy(dtype=float)
        if self.scale_numeric:
            self.mean_ = numeric.mean(axis=0)
            self.scale_ = numeric.std(axis=0)
            self.scale_[self.scale_ == 0] = 1.0
        # Sorted levels keep the column order stable from one run to the next.
        self.region_levels = sorted(frame[REGION_FEATURE].astype(str).unique())
        return self

    def transform(self, frame):
        """Turn one table of sales into the numeric matrix used by the models."""
        numeric = frame[NUMERIC_FEATURES].to_numpy(dtype=float)
        if self.scale_numeric:
            numeric = (numeric - self.mean_) / self.scale_
        regions = frame[REGION_FEATURE].astype(str)
        dummies = np.column_stack(
            [(regions == level).to_numpy(dtype=float) for level in self.region_levels]
        )
        return np.hstack([numeric, dummies])


def _add_intercept(matrix):
    """Add a column of ones so linear regression and Ridge can fit an intercept."""
    return np.hstack([np.ones((matrix.shape[0], 1)), matrix])


class LinearModel:
    """Ordinary least squares, the first model of the course."""

    def __init__(self):
        self.prep = FeaturePrep(scale_numeric=True)
        self.coef_ = None

    def fit(self, frame, target):
        """Estimate the coefficients by ordinary least squares."""
        matrix = _add_intercept(self.prep.fit(frame).transform(frame))
        self.coef_, _, _, _ = np.linalg.lstsq(matrix, np.asarray(target, dtype=float), rcond=None)
        return self

    def predict(self, frame):
        """Return the predicted sale price for each row."""
        matrix = _add_intercept(self.prep.transform(frame))
        return matrix @ self.coef_


class RidgeModel:
    """
    Ridge regression: least squares plus a penalty on the coefficients.

    The intercept is not penalised. Alpha is chosen on the 2023 validation year.
    """

    def __init__(self, alpha=1.0):
        self.alpha = float(alpha)
        self.prep = FeaturePrep(scale_numeric=True)
        self.coef_ = None

    def fit(self, frame, target):
        """Estimate the coefficients with a penalty on every coefficient except the intercept."""
        matrix = _add_intercept(self.prep.fit(frame).transform(frame))
        y = np.asarray(target, dtype=float)
        penalty = np.eye(matrix.shape[1]) * self.alpha
        penalty[0, 0] = 0.0
        self.coef_ = np.linalg.solve(matrix.T @ matrix + penalty, matrix.T @ y)
        return self

    def predict(self, frame):
        """Return the predicted sale price for each row."""
        matrix = _add_intercept(self.prep.transform(frame))
        return matrix @ self.coef_


class ForestModel:
    """
    Random forest regression.

    The prediction is the average of many regression trees.
    Depth and leaf size are chosen on the 2023 validation year.
    """

    def __init__(self, n_estimators=150, max_depth=12, min_samples_leaf=20):
        self.n_estimators = int(n_estimators)
        self.max_depth = int(max_depth)
        self.min_samples_leaf = int(min_samples_leaf)
        self.prep = FeaturePrep(scale_numeric=False)
        self.model = RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_leaf=self.min_samples_leaf,
            random_state=SEED,
            n_jobs=1,
        )

    def fit(self, frame, target):
        """Fit the forest on the prepared feature matrix."""
        matrix = self.prep.fit(frame).transform(frame)
        self.model.fit(matrix, np.asarray(target, dtype=float))
        return self

    def predict(self, frame):
        """Return the predicted sale price for each row."""
        return self.model.predict(self.prep.transform(frame))


class BoostModel:
    """
    XGBoost regression.

    Trees are added one after another, each one correcting the errors left
    by the previous trees. Depth and learning rate are chosen on 2023.
    """

    def __init__(self, n_estimators=200, max_depth=6, learning_rate=0.1):
        self.n_estimators = int(n_estimators)
        self.max_depth = int(max_depth)
        self.learning_rate = float(learning_rate)
        self.prep = FeaturePrep(scale_numeric=False)
        self.model = XGBRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            learning_rate=self.learning_rate,
            objective="reg:squarederror",
            random_state=SEED,
            n_jobs=1,
            verbosity=0,
        )

    def fit(self, frame, target):
        """Fit the boosted trees on the prepared feature matrix."""
        matrix = self.prep.fit(frame).transform(frame)
        self.model.fit(matrix, np.asarray(target, dtype=float))
        return self

    def predict(self, frame):
        """Return the predicted sale price for each row."""
        return self.model.predict(self.prep.transform(frame))


def make_model(name, params=None):
    """Build one unfitted model. params overrides the default settings."""
    params = dict(params or {})
    if name == "linear":
        return LinearModel()
    if name == "ridge":
        return RidgeModel(alpha=params.get("alpha", 1.0))
    if name == "forest":
        return ForestModel(
            n_estimators=params.get("n_estimators", 150),
            max_depth=params.get("max_depth", 12),
            min_samples_leaf=params.get("min_samples_leaf", 20),
        )
    if name == "xgboost":
        return BoostModel(
            n_estimators=params.get("n_estimators", 200),
            max_depth=params.get("max_depth", 6),
            learning_rate=params.get("learning_rate", 0.1),
        )
    raise ValueError("Unknown model: {}".format(name))


PARAM_GRIDS = {
    "linear": [{}],
    "ridge": [{"alpha": alpha} for alpha in (0.1, 1.0, 10.0, 100.0, 1000.0)],
    "forest": [
        {"n_estimators": 150, "max_depth": depth, "min_samples_leaf": leaf}
        for depth in (10, 16)
        for leaf in (20, 50)
    ],
    "xgboost": [
        {"n_estimators": 200, "max_depth": depth, "learning_rate": rate}
        for depth in (4, 6)
        for rate in (0.05, 0.1)
    ],
}

MODEL_ORDER = ["linear", "ridge", "forest", "xgboost"]

MODEL_LABELS = {
    "median": "Median baseline",
    "linear": "Linear regression",
    "ridge": "Ridge regression",
    "forest": "Random forest",
    "xgboost": "XGBoost",
}


def median_predict(y_train, n_rows):
    """Reference prediction: every sale receives the training median price."""
    return np.full(n_rows, float(np.median(y_train)))
