"""
Module huấn luyện mô hình scikit-learn và các phần mở rộng:
1. LinearRegression (scikit-learn) để đối chiếu với Gradient Descent tự cài đặt
2. Polynomial Regression (bậc 1..5) minh họa Overfitting (cả đa biến và đơn biến trên diện tích)
3. Ridge (L2) và Lasso (L1) Regularization để khắc phục Overfitting
"""

import time
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from src.evaluation import compute_regression_metrics


def train_sklearn_linear(
    X_train: np.ndarray, y_train: np.ndarray
) -> Tuple[LinearRegression, float]:
    """Huấn luyện LinearRegression chuẩn của scikit-learn và đo thời gian."""
    t0 = time.perf_counter()
    model = LinearRegression()
    model.fit(X_train, y_train)
    elapsed = time.perf_counter() - t0
    return model, elapsed


def train_ridge_lasso_models(
    X_train: np.ndarray,
    y_train: np.ndarray,
    alpha_ridge: float = 1.0,
    alpha_lasso: float = 0.02,
) -> Dict[str, object]:
    """Huấn luyện Ridge (L2) và Lasso (L1) trên tập đặc trưng hiện tại."""
    ridge = Ridge(alpha=alpha_ridge, random_state=42)
    t0 = time.perf_counter()
    ridge.fit(X_train, y_train)
    ridge_time = time.perf_counter() - t0

    lasso = Lasso(alpha=alpha_lasso, max_iter=10000, random_state=42)
    t0 = time.perf_counter()
    lasso.fit(X_train, y_train)
    lasso_time = time.perf_counter() - t0

    return {
        "ridge": ridge,
        "ridge_time": ridge_time,
        "lasso": lasso,
        "lasso_time": lasso_time,
    }


def evaluate_polynomial_overfitting_multivariate(
    X_train_num: np.ndarray,
    y_train: np.ndarray,
    X_test_num: np.ndarray,
    y_test: np.ndarray,
    max_degree: int = 4,
    ridge_alpha: float = 10.0,
    lasso_alpha: float = 0.05,
) -> pd.DataFrame:
    """
    Khảo sát Hồi quy đa thức đa biến (trên các đặc trưng số) từ bậc 1 đến max_degree
    để minh họa trực quan hiện tượng Overfitting và hiệu quả của Ridge/Lasso.
    """
    rows: List[Dict[str, object]] = []
    for deg in range(1, max_degree + 1):
        # 1. Hồi quy đa thức thường (không regularization)
        poly_ols = Pipeline(
            [
                ("poly", PolynomialFeatures(degree=deg, include_bias=False)),
                ("scaler", StandardScaler()),
                ("reg", LinearRegression()),
            ]
        )
        poly_ols.fit(X_train_num, y_train)
        n_poly_feats = poly_ols.named_steps["poly"].n_output_features_

        m_tr = compute_regression_metrics(y_train, poly_ols.predict(X_train_num))
        m_te = compute_regression_metrics(y_test, poly_ols.predict(X_test_num))

        # 2. Hồi quy đa thức + Ridge (L2)
        poly_ridge = Pipeline(
            [
                ("poly", PolynomialFeatures(degree=deg, include_bias=False)),
                ("scaler", StandardScaler()),
                ("reg", Ridge(alpha=ridge_alpha, random_state=42)),
            ]
        )
        poly_ridge.fit(X_train_num, y_train)
        m_tr_r = compute_regression_metrics(y_train, poly_ridge.predict(X_train_num))
        m_te_r = compute_regression_metrics(y_test, poly_ridge.predict(X_test_num))

        # 3. Hồi quy đa thức + Lasso (L1)
        poly_lasso = Pipeline(
            [
                ("poly", PolynomialFeatures(degree=deg, include_bias=False)),
                ("scaler", StandardScaler()),
                ("reg", Lasso(alpha=lasso_alpha, max_iter=50000, tol=1e-3, random_state=42)),
            ]
        )
        poly_lasso.fit(X_train_num, y_train)
        m_tr_l = compute_regression_metrics(y_train, poly_lasso.predict(X_train_num))
        m_te_l = compute_regression_metrics(y_test, poly_lasso.predict(X_test_num))

        rows.append(
            {
                "Bậc đa thức": deg,
                "Số đặc trưng": n_poly_feats,
                "OLS Train RMSE": m_tr["RMSE"],
                "OLS Test RMSE": m_te["RMSE"],
                "OLS Test R2": m_te["R2"],
                "Ridge Train RMSE": m_tr_r["RMSE"],
                "Ridge Test RMSE": m_te_r["RMSE"],
                "Ridge Test R2": m_te_r["R2"],
                "Lasso Train RMSE": m_tr_l["RMSE"],
                "Lasso Test RMSE": m_te_l["RMSE"],
                "Lasso Test R2": m_te_l["R2"],
            }
        )

    return pd.DataFrame(rows)


def evaluate_univariate_poly_demo(
    x_train: np.ndarray,
    y_train: np.ndarray,
    x_test: np.ndarray,
    y_test: np.ndarray,
    degrees: List[int],
    ridge_alpha: float = 1.0,
) -> Dict[str, object]:
    """
    Minh họa trực quan 2D (Diện tích -> Giá nhà) cho các bậc đa thức thấp & cao
    trên một tập mẫu con vừa phải để thấy rõ đường cong uốn éo khi Overfitting.
    """
    x_tr = np.asarray(x_train, dtype=np.float64).reshape(-1, 1)
    x_te = np.asarray(x_test, dtype=np.float64).reshape(-1, 1)

    x_min = float(min(x_tr.min(), x_te.min()))
    x_max = float(max(x_tr.max(), x_te.max()))
    x_grid = np.linspace(x_min, x_max, 250).reshape(-1, 1)

    curves: Dict[int, Dict[str, object]] = {}
    for deg in degrees:
        pipe_ols = Pipeline(
            [
                ("poly", PolynomialFeatures(degree=deg, include_bias=False)),
                ("scaler", StandardScaler()),
                ("reg", LinearRegression()),
            ]
        )
        pipe_ols.fit(x_tr, y_train)

        pipe_ridge = Pipeline(
            [
                ("poly", PolynomialFeatures(degree=deg, include_bias=False)),
                ("scaler", StandardScaler()),
                ("reg", Ridge(alpha=ridge_alpha)),
            ]
        )
        pipe_ridge.fit(x_tr, y_train)

        curves[deg] = {
            "y_grid_ols": pipe_ols.predict(x_grid),
            "y_grid_ridge": pipe_ridge.predict(x_grid),
            "train_rmse_ols": compute_regression_metrics(y_train, pipe_ols.predict(x_tr))["RMSE"],
            "test_rmse_ols": compute_regression_metrics(y_test, pipe_ols.predict(x_te))["RMSE"],
            "test_rmse_ridge": compute_regression_metrics(y_test, pipe_ridge.predict(x_te))["RMSE"],
        }

    return {
        "x_grid": x_grid.ravel(),
        "curves": curves,
    }


def sweep_regularization_alpha(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    degree: int = 2,
    alphas: np.ndarray | None = None,
) -> pd.DataFrame:
    """Quét siêu tham số alpha của Ridge & Lasso trên không gian đặc trưng đa thức bậc `degree`."""
    if alphas is None:
        alphas = np.logspace(-3, 2.5, 18)

    poly = PolynomialFeatures(degree=degree, include_bias=False)
    scaler = StandardScaler()
    X_tr_p = scaler.fit_transform(poly.fit_transform(X_train))
    X_te_p = scaler.transform(poly.transform(X_test))

    rows: List[Dict[str, object]] = []
    for alpha in alphas:
        a = float(alpha)
        ridge = Ridge(alpha=a, random_state=42).fit(X_tr_p, y_train)
        lasso = Lasso(alpha=a, max_iter=50000, tol=1e-3, random_state=42).fit(X_tr_p, y_train)

        r_tr = compute_regression_metrics(y_train, ridge.predict(X_tr_p))
        r_te = compute_regression_metrics(y_test, ridge.predict(X_te_p))
        l_tr = compute_regression_metrics(y_train, lasso.predict(X_tr_p))
        l_te = compute_regression_metrics(y_test, lasso.predict(X_te_p))

        rows.append(
            {
                "alpha": a,
                "Ridge Train RMSE": r_tr["RMSE"],
                "Ridge Test RMSE": r_te["RMSE"],
                "Ridge ||w||2": float(np.linalg.norm(ridge.coef_)),
                "Lasso Train RMSE": l_tr["RMSE"],
                "Lasso Test RMSE": l_te["RMSE"],
                "Lasso Số trọng số != 0": int(np.sum(np.abs(lasso.coef_) > 1e-6)),
                "Tổng số đặc trưng": int(X_tr_p.shape[1]),
            }
        )

    return pd.DataFrame(rows)
