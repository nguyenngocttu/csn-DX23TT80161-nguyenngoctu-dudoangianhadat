"""
Tự cài đặt thuật toán Hồi quy tuyến tính bằng Batch Gradient Descent với NumPy.

Công thức toán học:
    y_hat = X @ w + b
    Loss (MSE) = (1 / (2n)) * sum((y_hat - y)^2)   [hoặc chuẩn (1 / n) * sum((y_hat - y)^2)]
    (Ta sử dụng MSE chuẩn L = (1/n) * sum((y_hat - y)^2) để trực tiếp khớp RMSE = sqrt(MSE),
     đạo hàm: dL/dw = (2/n) * X^T @ (y_hat - y), dL/db = (2/n) * sum(y_hat - y))
"""

import time
from typing import Dict, List, Optional

import numpy as np


class NumpyGradientDescentRegressor:
    """Mô hình Hồi quy tuyến tính tự cài đặt bằng Batch Gradient Descent với NumPy."""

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

    def fit(self, X: np.ndarray, y: np.ndarray) -> "NumpyGradientDescentRegressor":
        X = np.asarray(X, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64).ravel()

        n_samples, n_features = X.shape
        w = np.zeros(n_features, dtype=np.float64)
        b = 0.0
        loss_history: List[float] = []
        diverged = False
        completed = 0

        lr = self.learning_rate
        l2 = self.l2_penalty
        inv_n = 1.0 / n_samples
        two_inv_n = 2.0 * inv_n

        t0 = time.perf_counter()
        for it in range(self.n_iters):
            y_pred = X @ w + b
            error = y_pred - y
            mse = float(np.dot(error, error) * inv_n)

            if not np.isfinite(mse) or mse > self.max_loss_threshold:
                diverged = True
                break

            loss_history.append(mse)

            # Đạo hàm theo w và b
            grad_w = (X.T @ error) * two_inv_n
            if l2 > 0.0:
                grad_w += 2.0 * l2 * w
            grad_b = float(np.sum(error) * two_inv_n)

            # Cập nhật tham số theo hướng ngược gradient
            w -= lr * grad_w
            b -= lr * grad_b
            completed = it + 1

        self.train_time_ = time.perf_counter() - t0
        self.weights_ = w
        self.bias_ = float(b)
        self.loss_history_ = loss_history
        self.diverged_ = diverged
        self.completed_iters_ = completed
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if self.weights_ is None:
            raise RuntimeError("Mô hình chưa được huấn luyện. Hãy gọi .fit() trước.")
        X = np.asarray(X, dtype=np.float64)
        return X @ self.weights_ + self.bias_


def experiment_learning_rates(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_test: np.ndarray,
    y_test: np.ndarray,
    learning_rates: List[float],
    n_iters: int = 800,
) -> Dict[float, Dict[str, object]]:
    """Thử nghiệm nhiều giá trị learning_rate trên cùng một tập dữ liệu."""
    results: Dict[float, Dict[str, object]] = {}
    for lr in learning_rates:
        model = NumpyGradientDescentRegressor(learning_rate=lr, n_iters=n_iters)
        model.fit(X_train, y_train)

        if model.diverged_ or len(model.loss_history_) == 0:
            test_rmse = float("nan")
            final_loss = float("nan")
            status = "Phân kỳ (Learning rate quá lớn)"
        else:
            preds = model.predict(X_test)
            test_rmse = float(np.sqrt(np.mean((preds - y_test) ** 2)))
            final_loss = model.loss_history_[-1]
            # Kiểm tra tốc độ hội tụ tương đối
            if len(model.loss_history_) > 10 and (
                model.loss_history_[0] - final_loss
            ) / max(model.loss_history_[0], 1e-12) < 0.7:
                status = "Hội tụ chậm"
            else:
                status = "Hội tụ ổn định"

        results[lr] = {
            "model": model,
            "loss_history": model.loss_history_,
            "final_loss": final_loss,
            "test_rmse": test_rmse,
            "diverged": model.diverged_,
            "completed_iters": model.completed_iters_,
            "train_time": model.train_time_,
            "status": status,
        }
    return results
