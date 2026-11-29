"""
Module đánh giá mô hình hồi quy:
- Các chỉ số: MAE, RMSE, R², MAPE
- Tổng hợp bảng so sánh nhiều mô hình
- Giải thích đóng góp tuyến tính của từng đặc trưng (feature contribution breakdown)
"""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Tính MAE, RMSE, R² và MAPE cho kết quả dự đoán."""
    y_true = np.asarray(y_true, dtype=np.float64).ravel()
    y_pred = np.asarray(y_pred, dtype=np.float64).ravel()

    if not np.all(np.isfinite(y_pred)):
        return {
            "MAE": float("nan"),
            "RMSE": float("nan"),
            "R2": float("nan"),
            "MAPE (%)": float("nan"),
        }

    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    r2 = float(r2_score(y_true, y_pred))

    nonzero = np.abs(y_true) > 1e-9
    if np.any(nonzero):
        mape = float(np.mean(np.abs((y_true[nonzero] - y_pred[nonzero]) / y_true[nonzero])) * 100.0)
    else:
        mape = float("nan")

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "MAPE (%)": mape,
    }


def build_feature_importance_df(
    feature_names: List[str], weights: np.ndarray
) -> pd.DataFrame:
    """Tạo bảng trọng số và mức độ ảnh hưởng tuyệt đối của từng đặc trưng."""
    df = pd.DataFrame(
        {
            "Đặc trưng": feature_names,
            "Trọng số (w)": weights,
            "Độ lớn |w|": np.abs(weights),
        }
    )
    return df.sort_values("Độ lớn |w|", ascending=False).reset_index(drop=True)


def explain_single_prediction(
    x_row: np.ndarray,
    weights: np.ndarray,
    bias: float,
    feature_names: List[str],
    top_k: int = 8,
) -> Tuple[float, pd.DataFrame]:
    """
    Phân rã giá dự đoán tuyến tính thành mức đóng góp từng thành phần:
        y_hat = bias + sum(w_j * x_j)
    """
    x_vec = np.asarray(x_row, dtype=np.float64).ravel()
    w_vec = np.asarray(weights, dtype=np.float64).ravel()
    contrib = x_vec * w_vec
    pred = float(bias + np.sum(contrib))

    df = pd.DataFrame(
        {
            "Yếu tố": feature_names,
            "Đóng góp (Tỷ VNĐ)": contrib,
            "Độ lớn": np.abs(contrib),
        }
    )
    df = df[df["Độ lớn"] > 1e-4].sort_values("Độ lớn", ascending=False).head(top_k)
    df = df[["Yếu tố", "Đóng góp (Tỷ VNĐ)"]].reset_index(drop=True)
    return pred, df
