/*
 * gd_core.c
 * Lõi thuật toán Hồi quy tuyến tính bằng Batch Gradient Descent viết bằng C thuần.
 * Được biên dịch thành thư viện động (.dll trên Windows / .so trên Linux) và gọi từ
 * Python thông qua thư viện chuẩn ctypes để so sánh tốc độ với NumPy.
 */

#include <math.h>
#include <stdlib.h>

#ifdef _WIN32
  #define EXPORT __declspec(dllexport)
#else
  #define EXPORT __attribute__((visibility("default")))
#endif

/*
 * Huấn luyện hồi quy tuyến tính bằng Batch Gradient Descent.
 *
 * Tham số:
 *   X                  : Con trỏ tới ma trận dữ liệu huấn luyện (n_samples x n_features), row-major
 *   y                  : Con trỏ tới vector giá trị mục tiêu (n_samples)
 *   n_samples          : Số lượng mẫu huấn luyện
 *   n_features         : Số lượng đặc trưng
 *   learning_rate      : Tốc độ học (alpha)
 *   n_iters            : Số vòng lặp tối đa
 *   l2_penalty         : Hệ số phạt L2 (0.0 cho hồi quy tuyến tính chuẩn)
 *   max_loss_threshold : Ngưỡng phát hiện phân kỳ (vd: 1e15)
 *   weights_out        : Mảng đầu ra lưu trọng số w (n_features), cần khởi tạo sẵn bộ nhớ
 *   bias_out           : Con trỏ lưu hệ số chặn b
 *   loss_history_out   : Mảng đầu ra lưu lịch sử MSE loss (n_iters)
 *   completed_iters_out: Con trỏ lưu số vòng lặp thực tế hoàn thành
 *
 * Giá trị trả về:
 *   0 nếu hội tụ bình thường, 1 nếu phát hiện phân kỳ (NaN/Inf/vượt ngưỡng), -1 nếu lỗi cấp phát bộ nhớ.
 */
EXPORT int gd_fit(
    const double* X,
    const double* y,
    int n_samples,
    int n_features,
    double learning_rate,
    int n_iters,
    double l2_penalty,
    double max_loss_threshold,
    double* weights_out,
    double* bias_out,
    double* loss_history_out,
    int* completed_iters_out
) {
    if (n_samples <= 0 || n_features <= 0 || n_iters <= 0) {
        *completed_iters_out = 0;
        *bias_out = 0.0;
        return 0;
    }

    double* grad_w = (double*)malloc((size_t)n_features * sizeof(double));
    if (grad_w == NULL) {
        return -1;
    }

    for (int j = 0; j < n_features; ++j) {
        weights_out[j] = 0.0;
    }
    double b = 0.0;

    const double inv_n = 1.0 / (double)n_samples;
    const double two_inv_n = 2.0 * inv_n;
    int diverged = 0;
    int completed = 0;

    for (int it = 0; it < n_iters; ++it) {
        for (int j = 0; j < n_features; ++j) {
            grad_w[j] = 0.0;
        }
        double grad_b = 0.0;
        double sum_sq_err = 0.0;

        /* Duyệt từng mẫu theo row-major giúp truy cập bộ nhớ liên tiếp (cache-friendly) */
        for (int i = 0; i < n_samples; ++i) {
            const double* row = X + (size_t)i * (size_t)n_features;
            double pred = b;
            for (int j = 0; j < n_features; ++j) {
                pred += row[j] * weights_out[j];
            }
            double err = pred - y[i];
            sum_sq_err += err * err;
            grad_b += err;

            for (int j = 0; j < n_features; ++j) {
                grad_w[j] += err * row[j];
            }
        }

        double mse = sum_sq_err * inv_n;
        if (!isfinite(mse) || mse > max_loss_threshold) {
            diverged = 1;
            break;
        }

        loss_history_out[it] = mse;

        /* Cập nhật trọng số w và hệ số chặn b */
        for (int j = 0; j < n_features; ++j) {
            double g = grad_w[j] * two_inv_n;
            if (l2_penalty > 0.0) {
                g += 2.0 * l2_penalty * weights_out[j];
            }
            weights_out[j] -= learning_rate * g;
        }
        b -= learning_rate * (grad_b * two_inv_n);
        completed = it + 1;
    }

    free(grad_w);
    *bias_out = b;
    *completed_iters_out = completed;
    return diverged;
}

/*
 * Tính giá trị dự đoán y_hat = X @ w + b trực tiếp bằng C.
 */
EXPORT void gd_predict(
    const double* X,
    const double* weights,
    double bias,
    int n_samples,
    int n_features,
    double* preds_out
) {
    for (int i = 0; i < n_samples; ++i) {
        const double* row = X + (size_t)i * (size_t)n_features;
        double pred = bias;
        for (int j = 0; j < n_features; ++j) {
            pred += row[j] * weights[j];
        }
        preds_out[i] = pred;
    }
}
