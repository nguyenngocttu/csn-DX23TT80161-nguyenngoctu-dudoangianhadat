"""
Module khám phá dữ liệu (EDA) và tiền xử lý dữ liệu nhà đất.
Hỗ trợ:
- Phát hiện giá trị thiếu và điểm ngoại lai (IQR)
- Điền giá trị thiếu (median cho biến số, mode cho biến phân loại)
- Mã hóa One-Hot Encoding cho các biến phân loại
- Chuẩn hóa StandardScaler, MinMaxScaler hoặc giữ nguyên (None) để so sánh
- Chuyển đổi dữ liệu đầu vào đơn lẻ từ form dự đoán thành vector đặc trưng khớp mô hình
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split


DEFAULT_NUMERIC_COLS = [
    "dien_tich",
    "so_phong_ngu",
    "so_phong_wc",
    "so_tang",
    "mat_tien_m",
    "khoang_cach_trung_tam_km",
    "nam_xay_dung",
]

DEFAULT_CATEGORICAL_COLS = ["vi_tri", "loai_duong", "phap_ly"]
DEFAULT_TARGET_COL = "gia_ty_vnd"


@dataclass
class EDASummary:
    n_rows: int
    n_cols: int
    missing_counts: Dict[str, int]
    total_missing: int
    outlier_counts: Dict[str, int]
    total_outlier_rows: int
    numeric_cols: List[str]
    categorical_cols: List[str]


@dataclass
class PreparedData:
    X_train: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_test: np.ndarray
    feature_names: List[str]
    cleaned_df: pd.DataFrame
    train_indices: np.ndarray
    test_indices: np.ndarray
    scaler_type: str
    scaler_params: Dict[str, np.ndarray] = field(default_factory=dict)
    numeric_cols: List[str] = field(default_factory=list)
    categorical_cols: List[str] = field(default_factory=list)
    target_col: str = DEFAULT_TARGET_COL
    imputation_values: Dict[str, object] = field(default_factory=dict)
    category_levels: Dict[str, List[str]] = field(default_factory=dict)
    n_outliers_removed: int = 0

    def transform_dataframe(self, df_input: pd.DataFrame) -> np.ndarray:
        """Biến đổi một DataFrame mới (vd: dữ liệu nhập từ form demo) theo đúng pipeline đã fit."""
        df = df_input.copy()

        # Điền giá trị thiếu theo tham số tập huấn luyện
        for col in self.numeric_cols:
            if col not in df.columns:
                df[col] = self.imputation_values[col]
            else:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(self.imputation_values[col])

        for col in self.categorical_cols:
            if col not in df.columns:
                df[col] = self.imputation_values[col]
            else:
                df[col] = df[col].fillna(self.imputation_values[col]).astype(str)

        # Tạo bảng đặc trưng đúng thứ tự cột đã fit
        encoded_frames = [df[self.numeric_cols].astype(float).reset_index(drop=True)]
        for col in self.categorical_cols:
            levels = self.category_levels.get(col, [])
            # drop_first: bỏ mức đầu tiên (reference level) để tránh đa cộng tuyến hoàn hảo
            for lvl in levels[1:]:
                col_name = f"{col}_{lvl}"
                encoded_frames.append(
                    pd.Series((df[col].values == lvl).astype(float), name=col_name)
                )

        X_df = pd.concat(encoded_frames, axis=1)
        # Đảm bảo đủ cột và đúng thứ tự feature_names
        for fname in self.feature_names:
            if fname not in X_df.columns:
                X_df[fname] = 0.0
        X = X_df[self.feature_names].to_numpy(dtype=np.float64)

        return apply_scaler(X, self.scaler_type, self.scaler_params)


def detect_columns(
    df: pd.DataFrame, target_col: str = DEFAULT_TARGET_COL
) -> Tuple[List[str], List[str]]:
    """Tự động nhận diện cột số và cột phân loại (loại trừ cột mục tiêu)."""
    feature_cols = [c for c in df.columns if c != target_col]
    numeric_cols = [
        c for c in feature_cols if pd.api.types.is_numeric_dtype(df[c])
    ]
    categorical_cols = [c for c in feature_cols if c not in numeric_cols]
    return numeric_cols, categorical_cols


def compute_iqr_outlier_mask(df: pd.DataFrame, cols: List[str], factor: float = 1.5) -> Tuple[pd.Series, Dict[str, int]]:
    """Phát hiện điểm ngoại lai theo quy tắc IQR (Q1 - factor*IQR, Q3 + factor*IQR)."""
    combined_mask = pd.Series(False, index=df.index)
    outlier_counts: Dict[str, int] = {}

    for col in cols:
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if pd.isna(iqr) or iqr == 0:
            outlier_counts[col] = 0
            continue
        lower = q1 - factor * iqr
        upper = q3 + factor * iqr
        col_mask = (series < lower) | (series > upper)
        outlier_counts[col] = int(col_mask.sum())
        combined_mask = combined_mask | col_mask.fillna(False)

    return combined_mask, outlier_counts


def analyze_dataset(df: pd.DataFrame, target_col: str = DEFAULT_TARGET_COL) -> EDASummary:
    """Tạo báo cáo tổng quan phục vụ bước Khám phá dữ liệu (EDA)."""
    numeric_cols, categorical_cols = detect_columns(df, target_col=target_col)
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    total_missing = int(sum(missing_counts.values()))

    check_cols = [c for c in [target_col, "dien_tich"] if c in df.columns]
    if not check_cols:
        check_cols = numeric_cols[:3]
    outlier_mask, outlier_counts = compute_iqr_outlier_mask(df, check_cols, factor=1.5)

    return EDASummary(
        n_rows=len(df),
        n_cols=df.shape[1],
        missing_counts=missing_counts,
        total_missing=total_missing,
        outlier_counts=outlier_counts,
        total_outlier_rows=int(outlier_mask.sum()),
        numeric_cols=numeric_cols,
        categorical_cols=categorical_cols,
    )


def fit_scaler(X_train: np.ndarray, scaler_type: str) -> Dict[str, np.ndarray]:
    """Tính tham số chuẩn hóa trên tập huấn luyện (tránh rò rỉ dữ liệu từ tập Test)."""
    if scaler_type == "standard":
        mean = np.mean(X_train, axis=0)
        std = np.std(X_train, axis=0)
        std = np.where(std < 1e-12, 1.0, std)
        return {"mean": mean, "std": std}
    elif scaler_type == "minmax":
        x_min = np.min(X_train, axis=0)
        x_max = np.max(X_train, axis=0)
        span = x_max - x_min
        span = np.where(span < 1e-12, 1.0, span)
        return {"min": x_min, "span": span}
    return {}


def apply_scaler(
    X: np.ndarray, scaler_type: str, scaler_params: Dict[str, np.ndarray]
) -> np.ndarray:
    """Áp dụng chuẩn hóa đã fit lên ma trận đặc trưng X."""
    if scaler_type == "standard" and scaler_params:
        return (X - scaler_params["mean"]) / scaler_params["std"]
    elif scaler_type == "minmax" and scaler_params:
        return (X - scaler_params["min"]) / scaler_params["span"]
    return X.astype(np.float64, copy=True)


def preprocess_housing_data(
    raw_df: pd.DataFrame,
    target_col: str = DEFAULT_TARGET_COL,
    remove_outliers: bool = True,
    iqr_factor: float = 1.5,
    scaler_type: str = "standard",
    test_size: float = 0.2,
    random_state: int = 42,
) -> PreparedData:
    """
    Thực hiện toàn bộ quy trình tiền xử lý dữ liệu:
    1. Loại bỏ dòng thiếu biến mục tiêu
    2. Điền giá trị thiếu (median cho số, mode cho phân loại)
    3. Lọc ngoại lai theo IQR (tùy chọn)
    4. One-Hot Encoding cho biến phân loại (drop_first=True)
    5. Chia tập Train/Test
    6. Chuẩn hóa dữ liệu (fit trên Train, transform lên cả Train và Test)
    """
    df = raw_df.copy()
    if target_col not in df.columns:
        raise ValueError(f"Không tìm thấy cột mục tiêu '{target_col}' trong dữ liệu.")

    df[target_col] = pd.to_numeric(df[target_col], errors="coerce")
    df = df.dropna(subset=[target_col]).reset_index(drop=True)

    numeric_cols, categorical_cols = detect_columns(df, target_col=target_col)

    # 1. Xử lý giá trị thiếu
    imputation_values: Dict[str, object] = {}
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        med = float(df[col].median())
        imputation_values[col] = med
        df[col] = df[col].fillna(med)

    for col in categorical_cols:
        mode_series = df[col].dropna().astype(str).mode()
        fill_val = str(mode_series.iloc[0]) if len(mode_series) > 0 else "Khác"
        imputation_values[col] = fill_val
        df[col] = df[col].fillna(fill_val).astype(str)

    # 2. Xử lý ngoại lai theo IQR trên biến mục tiêu và diện tích (nếu bật)
    n_outliers_removed = 0
    if remove_outliers:
        check_cols = [c for c in [target_col, "dien_tich"] if c in df.columns]
        if not check_cols:
            check_cols = [target_col]
        outlier_mask, _ = compute_iqr_outlier_mask(df, check_cols, factor=iqr_factor)
        n_outliers_removed = int(outlier_mask.sum())
        df = df.loc[~outlier_mask].reset_index(drop=True)

    # 3. One-Hot Encoding thủ công giữ cố định danh sách mức (levels)
    category_levels: Dict[str, List[str]] = {}
    encoded_frames = [df[numeric_cols].astype(float).reset_index(drop=True)]
    for col in categorical_cols:
        levels = sorted(df[col].unique().tolist())
        category_levels[col] = levels
        for lvl in levels[1:]:
            col_name = f"{col}_{lvl}"
            encoded_frames.append(
                pd.Series((df[col].values == lvl).astype(float), name=col_name)
            )

    X_df = pd.concat(encoded_frames, axis=1)
    feature_names = X_df.columns.tolist()
    X_all = X_df.to_numpy(dtype=np.float64)
    y_all = df[target_col].to_numpy(dtype=np.float64)

    # 4. Chia Train / Test
    indices = np.arange(len(df))
    idx_train, idx_test = train_test_split(
        indices, test_size=test_size, random_state=random_state
    )

    X_train_raw = X_all[idx_train]
    X_test_raw = X_all[idx_test]
    y_train = y_all[idx_train]
    y_test = y_all[idx_test]

    # 5. Chuẩn hóa dữ liệu (chỉ fit trên tập Train)
    scaler_params = fit_scaler(X_train_raw, scaler_type)
    X_train = apply_scaler(X_train_raw, scaler_type, scaler_params)
    X_test = apply_scaler(X_test_raw, scaler_type, scaler_params)

    return PreparedData(
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        feature_names=feature_names,
        cleaned_df=df,
        train_indices=idx_train,
        test_indices=idx_test,
        scaler_type=scaler_type,
        scaler_params=scaler_params,
        numeric_cols=numeric_cols,
        categorical_cols=categorical_cols,
        target_col=target_col,
        imputation_values=imputation_values,
        category_levels=category_levels,
        n_outliers_removed=n_outliers_removed,
    )
