"""
Wrapper Python sử dụng ctypes để gọi lõi Gradient Descent viết bằng ngôn ngữ C (gd_core.dll / .so),
kèm tiện ích benchmark so sánh tốc độ giữa C (ctypes), NumPy và scikit-learn.
"""

import ctypes
from pathlib import Path
import platform
import time
from typing import Dict, List, Optional

import numpy as np
from sklearn.linear_model import LinearRegression

from src.custom_gd import NumpyGradientDescentRegressor


def get_c_library_path() -> Path:
    core_dir = Path(__file__).resolve().parent
    system = platform.system()
    if system == "Windows":
        return core_dir / "gd_core.dll"
    elif system == "Darwin":
        return core_dir / "libgd_core.dylib"
    return core_dir / "libgd_core.so"


def is_c_library_available() -> bool:
    return get_c_library_path().exists()


def _load_c_library() -> ctypes.CDLL:
    lib_path = get_c_library_path()
    if not lib_path.exists():
        raise FileNotFoundError(
            f"Chưa tìm thấy thư viện C tại {lib_path}. "
            "Hãy chạy 'python src/c_core/build_c.py' để biên dịch."
        )
    lib = ctypes.CDLL(str(lib_path))

    double_ptr = ctypes.POINTER(ctypes.c_double)
    int_ptr = ctypes.POINTER(ctypes.c_int)

    lib.gd_fit.argtypes = [
        double_ptr,  # X
        double_ptr,  # y
        ctypes.c_int,  # n_samples
        ctypes.c_int,  # n_features
        ctypes.c_double,  # learning_rate
        ctypes.c_int,  # n_iters
        ctypes.c_double,  # l2_penalty
        ctypes.c_double,  # max_loss_threshold
        double_ptr,  # weights_out
        double_ptr,  # bias_out
        double_ptr,  # loss_history_out
        int_ptr,  # completed_iters_out
    ]
    lib.gd_fit.restype = ctypes.c_int

    lib.gd_predict.argtypes = [
        double_ptr,  # X
        double_ptr,  # weights
        ctypes.c_double,  # bias
        ctypes.c_int,  # n_samples
        ctypes.c_int,  # n_features
        double_ptr,  # preds_out
    ]
    lib.gd_predict.restype = None
    return lib


_C_LIB_CACHE: Optional[ctypes.CDLL] = None


def get_c_library() -> ctypes.CDLL:
    global _C_LIB_CACHE
    if _C_LIB_CACHE is None:
        _C_LIB_CACHE = _load_c_library()
    return _C_LIB_CACHE


class CGradientDescentRegressor:
    """Mô hình Hồi quy tuyến tính dùng lõi Gradient Descent viết bằng C qua ctypes."""

    def __init__(
        self,
        learning_rate: float = 0.05,
        n_iters: int = 1000,
        l2_penalty: float = 0.0,
        max_loss_threshold: float = 1e15,
    ) -> None:
        self.learning_rate = float(learning_rate)
        self.n_iters = int(n_iters)
        self.l2_penalty = float(l2_penalty)
        self.max_loss_threshold = float(max_loss_threshold)

        self.weights_: Optional[np.ndarray] = None
        self.bias_: float = 0.0
        self.loss_history_: List[float] = []
        self.train_time_: float = 0.0
        self.diverged_: bool = False
        self.completed_iters_: int = 0

    def fit(self, X: np.ndarray, y: np.ndarray) -> "CGradientDescentRegressor":
        lib = get_c_library()

        X_c = np.ascontiguousarray(X, dtype=np.float64)
        y_c = np.ascontiguousarray(np.ravel(y), dtype=np.float64)
        n_samples, n_features = X_c.shape

        weights_out = np.zeros(n_features, dtype=np.float64)
        loss_history_out = np.zeros(self.n_iters, dtype=np.float64)
        bias_out = ctypes.c_double(0.0)
        completed_out = ctypes.c_int(0)

        double_ptr = ctypes.POINTER(ctypes.c_double)

        t0 = time.perf_counter()
        status = lib.gd_fit(
            X_c.ctypes.data_as(double_ptr),
            y_c.ctypes.data_as(double_ptr),
            ctypes.c_int(n_samples),
            ctypes.c_int(n_features),
            ctypes.c_double(self.learning_rate),
            ctypes.c_int(self.n_iters),
            ctypes.c_double(self.l2_penalty),
            ctypes.c_double(self.max_loss_threshold),
            weights_out.ctypes.data_as(double_ptr),
            ctypes.byref(bias_out),
            loss_history_out.ctypes.data_as(double_ptr),
            ctypes.byref(completed_out),
        )
        self.train_time_ = time.perf_counter() - t0

        if status == -1:
            raise MemoryError("Lõi C không thể cấp phát bộ nhớ tạm.")

        self.weights_ = weights_out
        self.bias_ = float(bias_out.value)
        self.completed_iters_ = int(completed_out.value)
        self.diverged_ = bool(status == 1)
        self.loss_history_ = loss_history_out[: self.completed_iters_].tolist()
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.weights_ is None:
            raise RuntimeError("Mô hình chưa được huấn luyện. Hãy gọi .fit() trước.")
        lib = get_c_library()

        X_c = np.ascontiguousarray(X, dtype=np.float64)
        w_c = np.ascontiguousarray(self.weights_, dtype=np.float64)
        n_samples, n_features = X_c.shape
        preds_out = np.zeros(n_samples, dtype=np.float64)
        double_ptr = ctypes.POINTER(ctypes.c_double)

        lib.gd_predict(
            X_c.ctypes.data_as(double_ptr),
            w_c.ctypes.data_as(double_ptr),
            ctypes.c_double(self.bias_),
            ctypes.c_int(n_samples),
            ctypes.c_int(n_features),
            preds_out.ctypes.data_as(double_ptr),
        )
        return preds_out


def run_c_vs_numpy_benchmark(
    n_samples: int = 10000,
    n_features: int = 20,
    n_iters: int = 1000,
    learning_rate: float = 0.05,
    n_repeats: int = 3,
    seed: int = 42,
) -> Dict[str, object]:
    """
    Chạy benchmark so sánh thời gian thực thi và độ khớp kết quả giữa:
    - C core (ctypes)
    - NumPy Gradient Descent
    - scikit-learn LinearRegression (Closed-form / LAPACK SVD)
    """
    rng = np.random.default_rng(seed)
    X = rng.normal(0.0, 1.0, size=(n_samples, n_features))
    true_w = rng.uniform(-2.0, 2.0, size=n_features)
    y = X @ true_w + 3.5 + rng.normal(0.0, 0.5, size=n_samples)

    c_times: List[float] = []
    np_times: List[float] = []
    sk_times: List[float] = []

    c_model: Optional[CGradientDescentRegressor] = None
    np_model: Optional[NumpyGradientDescentRegressor] = None
    sk_model: Optional[LinearRegression] = None

    for _ in range(max(1, n_repeats)):
        c_model = CGradientDescentRegressor(learning_rate=learning_rate, n_iters=n_iters)
        c_model.fit(X, y)
        c_times.append(c_model.train_time_)

        np_model = NumpyGradientDescentRegressor(learning_rate=learning_rate, n_iters=n_iters)
        np_model.fit(X, y)
        np_times.append(np_model.train_time_)

        t0 = time.perf_counter()
        sk_model = LinearRegression()
        sk_model.fit(X, y)
        sk_times.append(time.perf_counter() - t0)

    c_median = float(np.median(c_times))
    np_median = float(np.median(np_times))
    sk_median = float(np.median(sk_times))

    max_weight_diff = float(np.max(np.abs(c_model.weights_ - np_model.weights_)))
    bias_diff = float(abs(c_model.bias_ - np_model.bias_))
    speedup_c_over_numpy = np_median / max(c_median, 1e-12)

    return {
        "n_samples": n_samples,
        "n_features": n_features,
        "n_iters": n_iters,
        "n_repeats": n_repeats,
        "c_time_ms": c_median * 1000.0,
        "numpy_time_ms": np_median * 1000.0,
        "sklearn_time_ms": sk_median * 1000.0,
        "speedup_c_vs_numpy": speedup_c_over_numpy,
        "max_weight_diff": max_weight_diff,
        "bias_diff": bias_diff,
        "c_final_loss": c_model.loss_history_[-1] if c_model.loss_history_ else float("nan"),
        "numpy_final_loss": np_model.loss_history_[-1] if np_model.loss_history_ else float("nan"),
    }
