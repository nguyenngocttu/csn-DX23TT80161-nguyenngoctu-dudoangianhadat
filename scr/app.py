"""
Ứng dụng Streamlit: Hồi quy tuyến tính dự đoán giá nhà đất (Đề tài 8)
Bao gồm đầy đủ yêu cầu bắt buộc và 3 phần mở rộng:
  1. Dữ liệu nhà đất Trà Vinh + Khám phá dữ liệu (EDA) + Tiền xử lý
  2. Tự cài đặt Gradient Descent bằng NumPy + Thử nghiệm Learning Rate & Chuẩn hóa + So sánh scikit-learn
  3. Đánh giá MAE, RMSE, R², Actual vs. Predicted, Residuals, Feature Importance
  4. Demo nhập thông tin nhà nhận giá dự đoán & giải thích đóng góp
  5. Mở rộng: Hồi quy đa thức, Overfitting, Ridge (L2) & Lasso (L1)
  6. Mở rộng: Lõi thuật toán Gradient Descent viết bằng C, gọi qua ctypes & Benchmark tốc độ
"""

from pathlib import Path
import sys
from typing import Dict, List

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from data.generate_dataset import generate_tra_vinh_housing_data
from src.c_core.build_c import build_c_library
from src.c_core.c_gd_wrapper import (
    CGradientDescentRegressor,
    get_c_library_path,
    is_c_library_available,
    run_c_vs_numpy_benchmark,
)
from src.custom_gd import NumpyGradientDescentRegressor, experiment_learning_rates
from src.evaluation import (
    build_feature_importance_df,
    compute_regression_metrics,
    explain_single_prediction,
)
from src.models import (
    evaluate_polynomial_overfitting_multivariate,
    evaluate_univariate_poly_demo,
    sweep_regularization_alpha,
    train_ridge_lasso_models,
    train_sklearn_linear,
)
from src.preprocessing import (
    DEFAULT_TARGET_COL,
    analyze_dataset,
    preprocess_housing_data,
)

st.set_page_config(
    page_title="Dự đoán giá nhà đất - Hồi quy tuyến tính",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Giao diện tinh gọn, sáng sủa cho đồ án Machine Learning
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    .hero-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #0284c7 100%);
        color: white;
        padding: 1.4rem 1.8rem;
        border-radius: 14px;
        margin-bottom: 1.2rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
    }
    .hero-card h1 {
        margin: 0 0 0.35rem 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: #ffffff;
    }
    .hero-card p {
        margin: 0;
        color: #dbeafe;
        font-size: 0.96rem;
    }
    .pred-box {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        border: 1px solid #10b981;
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        text-align: center;
    }
    .pred-box .price {
        font-size: 2.2rem;
        font-weight: 800;
        color: #065f46;
        margin: 0.25rem 0;
    }
    .pred-box .sub {
        font-size: 0.92rem;
        color: #047857;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 8px 14px;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


COLUMN_LABELS_VI = {
    "dien_tich": "Diện tích (m²)",
    "so_phong_ngu": "Số phòng ngủ",
    "so_phong_wc": "Số phòng vệ sinh (WC)",
    "so_tang": "Số tầng",
    "mat_tien_m": "Mặt tiền (m)",
    "khoang_cach_trung_tam_km": "Khoảng cách trung tâm (km)",
    "nam_xay_dung": "Năm xây dựng",
    "vi_tri": "Vị trí / Khu vực",
    "loai_duong": "Loại đường",
    "phap_ly": "Pháp lý",
    "gia_ty_vnd": "Giá bán (Tỷ VNĐ)",
}


def pretty_col(name: str) -> str:
    return COLUMN_LABELS_VI.get(name, name)


@st.cache_data
def load_default_dataset() -> pd.DataFrame:
    csv_path = ROOT_DIR / "data" / "nha_dat_tra_vinh.csv"
    if not csv_path.exists():
        df = generate_tra_vinh_housing_data(n_samples=500, seed=42, include_raw_issues=True)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        return df
    return pd.read_csv(csv_path)


def format_float(val: float, digits: int = 4) -> str:
    if val is None or not np.isfinite(val):
        return "NaN (Phân kỳ)"
    return f"{val:.{digits}f}"


# ==============================================================================
# HEADER
# ==============================================================================
st.markdown(
    """
    <div class="hero-card">
        <h1>🏠 Hồi quy tuyến tính dự đoán giá nhà đất (Đề tài 8)</h1>
        <p>
            Quy trình khoa học dữ liệu hoàn chỉnh: Khám phá dữ liệu (EDA) → Tiền xử lý →
            Tự cài đặt Gradient Descent (NumPy &amp; C/ctypes) → Đối chiếu scikit-learn →
            Hồi quy đa thức, Ridge/Lasso &amp; Demo dự đoán nhà đất Trà Vinh.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR CẤU HÌNH CHUNG
# ==============================================================================
with st.sidebar:
    st.header("⚙️ Cấu hình dữ liệu & mô hình")

    data_source = st.radio(
        "Nguồn dữ liệu",
        ["Dữ liệu nhà đất Trà Vinh (Mặc định)", "Tải lên file CSV khác"],
        index=0,
    )

    if data_source == "Tải lên file CSV khác":
        uploaded = st.file_uploader("Chọn file CSV", type=["csv"])
        if uploaded is not None:
            raw_df = pd.read_csv(uploaded)
            st.success(f"Đã tải {len(raw_df)} dòng, {raw_df.shape[1]} cột.")
        else:
            st.info("Chưa chọn file. Đang tạm dùng dữ liệu Trà Vinh.")
            raw_df = load_default_dataset()
    else:
        raw_df = load_default_dataset()

    numeric_candidates = [c for c in raw_df.columns if pd.api.types.is_numeric_dtype(raw_df[c])]
    default_target_idx = (
        numeric_candidates.index(DEFAULT_TARGET_COL)
        if DEFAULT_TARGET_COL in numeric_candidates
        else len(numeric_candidates) - 1
    )
    target_col = st.selectbox(
        "Cột mục tiêu (Giá nhà)",
        options=numeric_candidates,
        index=max(0, default_target_idx),
        format_func=pretty_col,
    )

    st.divider()
    st.subheader("Tiền xử lý & Chia dữ liệu")
    remove_outliers = st.checkbox("Loại bỏ ngoại lai theo IQR (1.5×IQR)", value=True)
    scaler_label_map = {
        "StandardScaler (Z-score)": "standard",
        "MinMaxScaler ([0, 1])": "minmax",
        "Không chuẩn hóa (Raw)": "none",
    }
    scaler_choice_label = st.selectbox(
        "Phương pháp chuẩn hóa",
        options=list(scaler_label_map.keys()),
        index=0,
    )
    scaler_type = scaler_label_map[scaler_choice_label]
    test_size = st.slider("Tỷ lệ tập kiểm thử (Test)", 0.10, 0.40, 0.20, 0.05)
    random_state = st.number_input("Random seed", min_value=0, max_value=9999, value=42, step=1)

    st.divider()
    st.subheader("Siêu tham số Gradient Descent")
    learning_rate = st.select_slider(
        "Learning rate (α)",
        options=[0.0001, 0.0005, 0.001, 0.005, 0.01, 0.03, 0.05, 0.1, 0.2, 0.5, 1.0],
        value=0.05,
    )
    n_iters = st.slider("Số vòng lặp (Epochs)", 100, 5000, 1200, 100)

    st.divider()
    c_ready = is_c_library_available()
    if c_ready:
        st.success(f"⚡ Lõi C (`{get_c_library_path().name}`): Sẵn sàng")
    else:
        st.warning("⚠️ Chưa biên dịch lõi C (`gd_core.dll`).")
        if st.button("🔨 Biên dịch lõi C ngay"):
            try:
                out_lib = build_c_library()
                st.success(f"Biên dịch thành công: {out_lib.name}")
                st.rerun()
            except Exception as exc:
                st.error(f"Biên dịch thất bại: {exc}")


# ==============================================================================
# CHẠY PIPELINE TIỀN XỬ LÝ & HUẤN LUYỆN CỐT LÕI
# ==============================================================================
eda_summary = analyze_dataset(raw_df, target_col=target_col)
prepared = preprocess_housing_data(
    raw_df=raw_df,
    target_col=target_col,
    remove_outliers=remove_outliers,
    scaler_type=scaler_type,
    test_size=float(test_size),
    random_state=int(random_state),
)

# Huấn luyện 3 mô hình tuyến tính chính để sử dụng xuyên suốt các tab
np_gd = NumpyGradientDescentRegressor(learning_rate=learning_rate, n_iters=n_iters)
np_gd.fit(prepared.X_train, prepared.y_train)

sk_lr, sk_time = train_sklearn_linear(prepared.X_train, prepared.y_train)

c_gd = None
if is_c_library_available():
    c_gd = CGradientDescentRegressor(learning_rate=learning_rate, n_iters=n_iters)
    c_gd.fit(prepared.X_train, prepared.y_train)

rl_models = train_ridge_lasso_models(
    prepared.X_train, prepared.y_train, alpha_ridge=2.0, alpha_lasso=0.01
)
ridge_default = rl_models["ridge"]
lasso_default = rl_models["lasso"]

# Tính dự đoán & metrics cho các mô hình chính
y_tr_np = np_gd.predict(prepared.X_train) if not np_gd.diverged_ else np.full_like(prepared.y_train, np.nan)
y_te_np = np_gd.predict(prepared.X_test) if not np_gd.diverged_ else np.full_like(prepared.y_test, np.nan)
m_tr_np = compute_regression_metrics(prepared.y_train, y_tr_np)
m_te_np = compute_regression_metrics(prepared.y_test, y_te_np)

y_tr_sk = sk_lr.predict(prepared.X_train)
y_te_sk = sk_lr.predict(prepared.X_test)
m_tr_sk = compute_regression_metrics(prepared.y_train, y_tr_sk)
m_te_sk = compute_regression_metrics(prepared.y_test, y_te_sk)

if c_gd is not None and not c_gd.diverged_:
    y_tr_c = c_gd.predict(prepared.X_train)
    y_te_c = c_gd.predict(prepared.X_test)
else:
    y_tr_c = np.full_like(prepared.y_train, np.nan)
    y_te_c = np.full_like(prepared.y_test, np.nan)
m_tr_c = compute_regression_metrics(prepared.y_train, y_tr_c)
m_te_c = compute_regression_metrics(prepared.y_test, y_te_c)


# ==============================================================================
# CÁC TAB CHỨC NĂNG
# ==============================================================================
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "📊 1. Khám phá & Tiền xử lý",
        "📉 2. Gradient Descent & So sánh",
        "🎯 3. Đánh giá & Trực quan hóa",
        "🏡 4. Demo Dự đoán giá nhà",
        "📈 5. Đa thức, Overfitting & Ridge/Lasso",
        "⚡ 6. Lõi C (ctypes) & Benchmark",
    ]
)

# ==============================================================================
# TAB 1: KHÁM PHÁ DỮ LIỆU & TIỀN XỬ LÝ
# ==============================================================================
with tab1:
    st.subheader("1.1. Tổng quan bộ dữ liệu & Chất lượng dữ liệu thô")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Số mẫu ban đầu", f"{eda_summary.n_rows}")
    c2.metric("Số thuộc tính", f"{eda_summary.n_cols}")
    c3.metric("Ô dữ liệu thiếu", f"{eda_summary.total_missing}")
    c4.metric("Ngoại lai phát hiện (IQR)", f"{eda_summary.total_outlier_rows}")
    c5.metric("Mẫu sau làm sạch", f"{len(prepared.cleaned_df)}", delta=f"-{prepared.n_outliers_removed} ngoại lai" if remove_outliers else "Giữ nguyên")

    col_miss, col_prep = st.columns([1, 1])
    with col_miss:
        st.markdown("**Thống kê giá trị thiếu theo cột (trước xử lý):**")
        miss_df = pd.DataFrame(
            {
                "Thuộc tính": [pretty_col(k) for k in eda_summary.missing_counts.keys()],
                "Số ô thiếu": list(eda_summary.missing_counts.values()),
                "Tỷ lệ (%)": [round(v / max(1, eda_summary.n_rows) * 100, 2) for v in eda_summary.missing_counts.values()],
            }
        )
        st.dataframe(miss_df, width="stretch", hide_index=True)

    with col_prep:
        st.markdown("**Tóm tắt quy trình Tiền xử lý đã áp dụng:**")
        st.info(
            f"""
            - **Điền giá trị thiếu:** Dùng trung vị (*median*) cho {len(prepared.numeric_cols)} cột số và giá trị phổ biến nhất (*mode*) cho {len(prepared.categorical_cols)} cột phân loại.
            - **Xử lý ngoại lai:** {'Đã lọc bỏ ' + str(prepared.n_outliers_removed) + ' mẫu vượt ngưỡng 1.5×IQR.' if remove_outliers else 'Đang tắt lọc ngoại lai.'}
            - **Mã hóa One-Hot Encoding:** Biến đổi {len(prepared.categorical_cols)} biến phân loại (drop_first=True) → tổng cộng **{len(prepared.feature_names)} đặc trưng** đầu vào.
            - **Chuẩn hóa:** `{scaler_choice_label}` (chỉ fit trên tập Train gồm **{len(prepared.X_train)}** mẫu, áp dụng lên Test gồm **{len(prepared.X_test)}** mẫu để tránh rò rỉ dữ liệu).
            """
        )

    st.divider()
    st.subheader("1.2. Khám phá dữ liệu trực quan (EDA)")

    clean_df = prepared.cleaned_df
    if "vi_tri" in clean_df.columns:
        selected_areas = st.multiselect(
            "Lọc nhanh theo Khu vực / Phường xã Trà Vinh:",
            options=sorted(clean_df["vi_tri"].unique().tolist()),
            default=[],
            placeholder="Để trống để xem tất cả khu vực...",
        )
        view_df = clean_df[clean_df["vi_tri"].isin(selected_areas)] if selected_areas else clean_df
    else:
        view_df = clean_df

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        fig_hist = px.histogram(
            view_df,
            x=target_col,
            nbins=30,
            marginal="box",
            title=f"Phân phối {pretty_col(target_col)}",
            labels={target_col: pretty_col(target_col)},
            color_discrete_sequence=["#0284c7"],
        )
        fig_hist.update_layout(height=370)
        st.plotly_chart(fig_hist, width="stretch")

    with chart_col2:
        x_scatter = "dien_tich" if "dien_tich" in view_df.columns else prepared.numeric_cols[0]
        color_col = "loai_duong" if "loai_duong" in view_df.columns else None
        fig_sc = px.scatter(
            view_df,
            x=x_scatter,
            y=target_col,
            color=color_col,
            hover_data=[c for c in ["vi_tri", "so_phong_ngu", "so_tang"] if c in view_df.columns],
            title=f"Quan hệ giữa {pretty_col(x_scatter)} và {pretty_col(target_col)}",
            labels={x_scatter: pretty_col(x_scatter), target_col: pretty_col(target_col)},
        )
        fig_sc.update_layout(height=370)
        st.plotly_chart(fig_sc, width="stretch")

    chart_col3, chart_col4 = st.columns(2)
    with chart_col3:
        if "vi_tri" in view_df.columns:
            order_vt = (
                view_df.groupby("vi_tri")[target_col]
                .median()
                .sort_values(ascending=False)
                .index.tolist()
            )
            fig_box = px.box(
                view_df,
                x="vi_tri",
                y=target_col,
                category_orders={"vi_tri": order_vt},
                title="Phân bố giá nhà theo Khu vực tại Trà Vinh",
                labels={"vi_tri": "Khu vực", target_col: pretty_col(target_col)},
                color_discrete_sequence=["#0d9488"],
            )
            fig_box.update_layout(height=420, xaxis_tickangle=-35)
            st.plotly_chart(fig_box, width="stretch")
        else:
            st.write("Bảng thống kê mô tả các biến số:")
            st.dataframe(view_df[prepared.numeric_cols + [target_col]].describe().T, width="stretch")

    with chart_col4:
        corr_cols = [c for c in prepared.numeric_cols + [target_col] if c in view_df.columns]
        corr_mat = view_df[corr_cols].corr()
        corr_labels = [pretty_col(c) for c in corr_cols]
        fig_corr = px.imshow(
            corr_mat.values,
            x=corr_labels,
            y=corr_labels,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Ma trận tương quan Pearson (Các biến số)",
        )
        fig_corr.update_layout(height=420)
        st.plotly_chart(fig_corr, width="stretch")

    with st.expander("🔍 Xem dữ liệu mẫu sau khi làm sạch & thống kê mô tả"):
        st.dataframe(view_df.head(50), width="stretch")
        st.markdown("**Thống kê mô tả các cột số:**")
        st.dataframe(view_df[prepared.numeric_cols + [target_col]].describe().round(3).T, width="stretch")


# ==============================================================================
# TAB 2: TỰ CÀI ĐẶT GRADIENT DESCENT, LEARNING RATE, CHUẨN HÓA & SO SÁNH SKLEARN
# ==============================================================================
with tab2:
    st.subheader("2.1. Huấn luyện Gradient Descent tự cài đặt (NumPy) & Hàm mất mát")

    if np_gd.diverged_:
        st.error(
            f"⚠️ **Gradient Descent đã PHÂN KỲ** ở vòng lặp {np_gd.completed_iters_} với "
            f"`learning_rate = {learning_rate}` và chuẩn hóa `{scaler_choice_label}`! "
            "Hãy giảm `learning_rate` (ví dụ 0.01 hoặc 0.05) hoặc bật chuẩn hóa `StandardScaler` ở thanh bên trái."
        )
    else:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Loss ban đầu (MSE)", f"{np_gd.loss_history_[0]:.4f}")
        k2.metric("Loss cuối (MSE)", f"{np_gd.loss_history_[-1]:.4f}")
        k3.metric("Test RMSE (NumPy GD)", format_float(m_te_np["RMSE"], 4))
        k4.metric("Test R² (NumPy GD)", format_float(m_te_np["R2"], 4))

        fig_loss = go.Figure()
        fig_loss.add_trace(
            go.Scatter(
                x=list(range(1, len(np_gd.loss_history_) + 1)),
                y=np_gd.loss_history_,
                mode="lines",
                name="NumPy Gradient Descent",
                line=dict(color="#2563eb", width=2.5),
            )
        )
        if c_gd is not None and not c_gd.diverged_ and c_gd.loss_history_:
            fig_loss.add_trace(
                go.Scatter(
                    x=list(range(1, len(c_gd.loss_history_) + 1)),
                    y=c_gd.loss_history_,
                    mode="lines",
                    name="C Core (ctypes) GD",
                    line=dict(color="#16a34a", width=2, dash="dot"),
                )
            )
        sk_train_mse = float(np.mean((y_tr_sk - prepared.y_train) ** 2))
        fig_loss.add_hline(
            y=sk_train_mse,
            line_dash="dash",
            line_color="#dc2626",
            annotation_text=f"sklearn LinearRegression MSE = {sk_train_mse:.4f}",
            annotation_position="top right",
        )
        fig_loss.update_layout(
            title=f"Đường cong hàm mất mát MSE qua {n_iters} vòng lặp (α = {learning_rate}, chuẩn hóa: {scaler_choice_label})",
            xaxis_title="Vòng lặp (Iteration)",
            yaxis_title="MSE Loss (Tỷ VNĐ²)",
            height=380,
        )
        st.plotly_chart(fig_loss, width="stretch")

    st.divider()
    st.subheader("2.2. Đối chiếu trực tiếp với `LinearRegression` của `scikit-learn`")

    compare_rows = [
        {
            "Mô hình": "NumPy Gradient Descent (Tự cài đặt)",
            "Train RMSE": format_float(m_tr_np["RMSE"]),
            "Test MAE": format_float(m_te_np["MAE"]),
            "Test RMSE": format_float(m_te_np["RMSE"]),
            "Test R²": format_float(m_te_np["R2"]),
            "Thời gian fit (ms)": f"{np_gd.train_time_ * 1000:.3f}",
            "Lệch trọng số max so với sklearn": (
                f"{np.max(np.abs(np_gd.weights_ - sk_lr.coef_)):.2e}"
                if not np_gd.diverged_
                else "Phân kỳ"
            ),
        },
        {
            "Mô hình": "scikit-learn LinearRegression (SVD)",
            "Train RMSE": format_float(m_tr_sk["RMSE"]),
            "Test MAE": format_float(m_te_sk["MAE"]),
            "Test RMSE": format_float(m_te_sk["RMSE"]),
            "Test R²": format_float(m_te_sk["R2"]),
            "Thời gian fit (ms)": f"{sk_time * 1000:.3f}",
            "Lệch trọng số max so với sklearn": "0.00e+00 (Chuẩn đối chiếu)",
        },
    ]
    if c_gd is not None:
        compare_rows.insert(
            1,
            {
                "Mô hình": "C Core Gradient Descent (ctypes)",
                "Train RMSE": format_float(m_tr_c["RMSE"]),
                "Test MAE": format_float(m_te_c["MAE"]),
                "Test RMSE": format_float(m_te_c["RMSE"]),
                "Test R²": format_float(m_te_c["R2"]),
                "Thời gian fit (ms)": f"{c_gd.train_time_ * 1000:.3f}",
                "Lệch trọng số max so với sklearn": (
                    f"{np.max(np.abs(c_gd.weights_ - sk_lr.coef_)):.2e}"
                    if not c_gd.diverged_
                    else "Phân kỳ"
                ),
            },
        )
    st.dataframe(pd.DataFrame(compare_rows), width="stretch", hide_index=True)

    st.divider()
    st.subheader("2.3. Thử nghiệm Learning Rate & Ảnh hưởng của Chuẩn hóa dữ liệu")

    exp_col1, exp_col2 = st.columns(2)
    with exp_col1:
        st.markdown("**A. Khảo sát nhiều Learning Rate trên dữ liệu hiện tại**")
        lr_candidates = [0.001, 0.005, 0.02, 0.05, 0.15, 0.5]
        lr_results = experiment_learning_rates(
            prepared.X_train,
            prepared.y_train,
            prepared.X_test,
            prepared.y_test,
            learning_rates=lr_candidates,
            n_iters=min(n_iters, 1000),
        )

        fig_lr = go.Figure()
        lr_table_rows = []
        for lr_val, info in lr_results.items():
            hist = info["loss_history"]
            if len(hist) > 0 and not info["diverged"]:
                fig_lr.add_trace(
                    go.Scatter(
                        x=list(range(1, len(hist) + 1)),
                        y=hist,
                        mode="lines",
                        name=f"α = {lr_val}",
                    )
                )
            lr_table_rows.append(
                {
                    "Learning rate": lr_val,
                    "Vòng lặp hoàn thành": info["completed_iters"],
                    "Loss cuối (MSE)": format_float(info["final_loss"], 4),
                    "Test RMSE": format_float(info["test_rmse"], 4),
                    "Nhận xét": info["status"],
                }
            )
        fig_lr.update_layout(
            title="So sánh đường cong hội tụ theo Learning Rate",
            xaxis_title="Iteration",
            yaxis_title="MSE Loss",
            height=340,
        )
        st.plotly_chart(fig_lr, width="stretch")
        st.dataframe(pd.DataFrame(lr_table_rows), width="stretch", hide_index=True)

    with exp_col2:
        st.markdown("**B. So sánh Tác động của Chuẩn hóa dữ liệu (cùng α = 0.05)**")
        norm_rows = []
        fig_norm = go.Figure()
        for label_s, key_s in [
            ("Không chuẩn hóa (Raw)", "none"),
            ("MinMaxScaler ([0, 1])", "minmax"),
            ("StandardScaler (Z-score)", "standard"),
        ]:
            prep_s = preprocess_housing_data(
                raw_df=raw_df,
                target_col=target_col,
                remove_outliers=remove_outliers,
                scaler_type=key_s,
                test_size=float(test_size),
                random_state=int(random_state),
            )
            gd_s = NumpyGradientDescentRegressor(learning_rate=0.05, n_iters=600)
            gd_s.fit(prep_s.X_train, prep_s.y_train)
            if not gd_s.diverged_ and gd_s.loss_history_:
                m_s = compute_regression_metrics(prep_s.y_test, gd_s.predict(prep_s.X_test))
                fig_norm.add_trace(
                    go.Scatter(
                        x=list(range(1, len(gd_s.loss_history_) + 1)),
                        y=gd_s.loss_history_,
                        mode="lines",
                        name=label_s,
                    )
                )
                status_s = "Hội tụ tốt"
                rmse_s = m_s["RMSE"]
                r2_s = m_s["R2"]
                last_loss_s = gd_s.loss_history_[-1]
            else:
                status_s = f"Phân kỳ ngay vòng {gd_s.completed_iters_} (thang đo quá chênh lệch)"
                rmse_s = float("nan")
                r2_s = float("nan")
                last_loss_s = float("nan")

            norm_rows.append(
                {
                    "Chuẩn hóa": label_s,
                    "Loss cuối": format_float(last_loss_s, 4),
                    "Test RMSE": format_float(rmse_s, 4),
                    "Test R²": format_float(r2_s, 4),
                    "Trạng thái": status_s,
                }
            )

        fig_norm.update_layout(
            title="Ảnh hưởng chuẩn hóa đến tốc độ hội tụ (α = 0.05, 600 vòng)",
            xaxis_title="Iteration",
            yaxis_title="MSE Loss",
            height=340,
        )
        st.plotly_chart(fig_norm, width="stretch")
        st.dataframe(pd.DataFrame(norm_rows), width="stretch", hide_index=True)

    st.success(
        "**Nhận xét chuyên môn:** Khi không chuẩn hóa, biến `nam_xay_dung` (~2020) và `dien_tich` (~150) có biên độ lớn hơn hàng trăm lần so với biến One-Hot (`0/1`), làm mặt phẳng hàm mất mát bị kéo dẹt mạnh nên Gradient Descent dễ phân kỳ ở mức `α = 0.05`. Sau khi dùng `StandardScaler`, Gradient Descent hội tụ rất nhanh và cho trọng số gần như trùng khớp hoàn toàn với nghiệm giải tích của `scikit-learn`."
    )


# ==============================================================================
# TAB 3: ĐÁNH GIÁ MÔ HÌNH & TRỰC QUAN HÓA
# ==============================================================================
with tab3:
    st.subheader("3.1. Chỉ số đánh giá MAE, RMSE, R² trên Tập Train & Test")

    model_options = ["NumPy Gradient Descent", "scikit-learn LinearRegression", "Ridge (L2)", "Lasso (L1)"]
    if c_gd is not None:
        model_options.insert(1, "C Core Gradient Descent (ctypes)")

    eval_choice = st.selectbox("Chọn mô hình để phân tích chi tiết:", model_options, index=0)

    if eval_choice == "NumPy Gradient Descent":
        sel_tr_pred, sel_te_pred = y_tr_np, y_te_np
        sel_weights = np_gd.weights_
    elif eval_choice == "C Core Gradient Descent (ctypes)" and c_gd is not None:
        sel_tr_pred, sel_te_pred = y_tr_c, y_te_c
        sel_weights = c_gd.weights_
    elif eval_choice == "scikit-learn LinearRegression":
        sel_tr_pred, sel_te_pred = y_tr_sk, y_te_sk
        sel_weights = sk_lr.coef_
    elif eval_choice == "Ridge (L2)":
        sel_tr_pred = ridge_default.predict(prepared.X_train)
        sel_te_pred = ridge_default.predict(prepared.X_test)
        sel_weights = ridge_default.coef_
    else:
        sel_tr_pred = lasso_default.predict(prepared.X_train)
        sel_te_pred = lasso_default.predict(prepared.X_test)
        sel_weights = lasso_default.coef_

    m_sel_tr = compute_regression_metrics(prepared.y_train, sel_tr_pred)
    m_sel_te = compute_regression_metrics(prepared.y_test, sel_te_pred)

    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric("Test MAE (Tỷ VNĐ)", format_float(m_sel_te["MAE"], 4), delta=f"Train: {format_float(m_sel_tr['MAE'], 4)}", delta_color="off")
    mc2.metric("Test RMSE (Tỷ VNĐ)", format_float(m_sel_te["RMSE"], 4), delta=f"Train: {format_float(m_sel_tr['RMSE'], 4)}", delta_color="off")
    mc3.metric("Test R²", format_float(m_sel_te["R2"], 4), delta=f"Train: {format_float(m_sel_tr['R2'], 4)}", delta_color="off")
    mc4.metric("Test MAPE (%)", format_float(m_sel_te["MAPE (%)"], 2), delta="Sai số tương đối TB", delta_color="off")

    if not np.all(np.isfinite(sel_te_pred)):
        st.error("Mô hình đang phân kỳ nên không thể vẽ biểu đồ đánh giá. Hãy chọn lại siêu tham số ở thanh bên trái.")
    else:
        g1, g2 = st.columns(2)
        with g1:
            min_v = float(min(prepared.y_test.min(), sel_te_pred.min()))
            max_v = float(max(prepared.y_test.max(), sel_te_pred.max()))
            fig_ap = go.Figure()
            fig_ap.add_trace(
                go.Scatter(
                    x=prepared.y_test,
                    y=sel_te_pred,
                    mode="markers",
                    name="Mẫu tập Test",
                    marker=dict(color="#0284c7", size=8, opacity=0.78),
                    hovertemplate="Thực tế: %{x:.2f} tỷ<br>Dự đoán: %{y:.2f} tỷ<extra></extra>",
                )
            )
            fig_ap.add_trace(
                go.Scatter(
                    x=[min_v, max_v],
                    y=[min_v, max_v],
                    mode="lines",
                    name="Đường lý tưởng (y = x)",
                    line=dict(color="#dc2626", dash="dash", width=2),
                )
            )
            fig_ap.update_layout(
                title=f"Giá thực tế vs. Giá dự đoán ({eval_choice})",
                xaxis_title="Giá thực tế (Tỷ VNĐ)",
                yaxis_title="Giá dự đoán (Tỷ VNĐ)",
                height=400,
            )
            st.plotly_chart(fig_ap, width="stretch")

        with g2:
            residuals = prepared.y_test - sel_te_pred
            fig_res = px.histogram(
                x=residuals,
                nbins=26,
                marginal="box",
                title="Phân phối phần dư (Residuals = Thực tế − Dự đoán)",
                labels={"x": "Sai số dự đoán (Tỷ VNĐ)"},
                color_discrete_sequence=["#7c3aed"],
            )
            fig_res.add_vline(x=0, line_dash="dash", line_color="#111827")
            fig_res.update_layout(height=400)
            st.plotly_chart(fig_res, width="stretch")

        st.subheader("3.2. Mức độ ảnh hưởng của các đặc trưng (Trọng số mô hình)")
        imp_df = build_feature_importance_df(prepared.feature_names, sel_weights)
        top_imp = imp_df.head(15).iloc[::-1]
        fig_imp = px.bar(
            top_imp,
            x="Trọng số (w)",
            y="Đặc trưng",
            orientation="h",
            color="Trọng số (w)",
            color_continuous_scale="RdBu",
            title=f"Top 15 đặc trưng có trọng số lớn nhất ({eval_choice})",
        )
        fig_imp.update_layout(height=450)
        st.plotly_chart(fig_imp, width="stretch")


# ==============================================================================
# TAB 4: DEMO NHẬP THÔNG TIN NHÀ & NHẬN GIÁ DỰ ĐOÁN
# ==============================================================================
with tab4:
    st.subheader("4.1. Nhập thông tin bất động sản để dự đoán giá bán")

    pred_model_names = ["scikit-learn LinearRegression", "NumPy Gradient Descent", "Ridge (L2)", "Lasso (L1)"]
    if c_gd is not None and not c_gd.diverged_:
        pred_model_names.insert(1, "C Core Gradient Descent (ctypes)")

    chosen_pred_model = st.selectbox(
        "Chọn mô hình sử dụng để dự đoán:",
        pred_model_names,
        index=0,
    )

    clean_df = prepared.cleaned_df
    input_values: Dict[str, object] = {}

    with st.form("house_prediction_form"):
        col_left, col_right = st.columns(2)
        num_cols = prepared.numeric_cols
        cat_cols = prepared.categorical_cols

        with col_left:
            st.markdown("**Thông số vật lý & kỹ thuật**")
            for col in num_cols:
                s = clean_df[col]
                c_min = float(s.min())
                c_max = float(s.max())
                c_med = float(s.median())
                is_int_like = col in {"so_phong_ngu", "so_phong_wc", "so_tang", "nam_xay_dung"}
                if is_int_like:
                    input_values[col] = st.slider(
                        pretty_col(col),
                        min_value=int(np.floor(c_min)),
                        max_value=int(np.ceil(c_max)),
                        value=int(round(c_med)),
                        step=1,
                    )
                else:
                    step_val = 0.5 if (c_max - c_min) <= 50 else 5.0
                    input_values[col] = st.number_input(
                        pretty_col(col),
                        min_value=float(max(0.0, round(c_min * 0.5, 2))),
                        max_value=float(round(c_max * 1.5, 2)),
                        value=float(round(c_med, 1)),
                        step=step_val,
                    )

        with col_right:
            st.markdown("**Vị trí & Pháp lý**")
            for col in cat_cols:
                opts = prepared.category_levels.get(col, sorted(clean_df[col].unique().tolist()))
                input_values[col] = st.selectbox(pretty_col(col), options=opts, index=0)

            st.caption(
                "💡 Mẹo thử nghiệm: Thay đổi *Diện tích*, *Vị trí* (Phường 1 so với Huyện Càng Long) "
                "hoặc *Loại đường* (Mặt tiền so với Hẻm xe máy) để quan sát sự thay đổi giá dự đoán."
            )

        submitted = st.form_submit_button("🔮 Dự đoán giá nhà ngay", type="primary", width="stretch")

    # Luôn hiển thị kết quả cho giá trị mặc định hoặc giá trị vừa submit
    user_df = pd.DataFrame([input_values])
    X_user = prepared.transform_dataframe(user_df)

    # Chọn trọng số & bias theo mô hình được chọn
    if chosen_pred_model == "NumPy Gradient Descent" and not np_gd.diverged_:
        w_sel, b_sel, rmse_ref = np_gd.weights_, np_gd.bias_, m_te_np["RMSE"]
    elif chosen_pred_model == "C Core Gradient Descent (ctypes)" and c_gd is not None and not c_gd.diverged_:
        w_sel, b_sel, rmse_ref = c_gd.weights_, c_gd.bias_, m_te_c["RMSE"]
    elif chosen_pred_model == "Ridge (L2)":
        w_sel, b_sel = ridge_default.coef_, float(ridge_default.intercept_)
        rmse_ref = compute_regression_metrics(prepared.y_test, ridge_default.predict(prepared.X_test))["RMSE"]
    elif chosen_pred_model == "Lasso (L1)":
        w_sel, b_sel = lasso_default.coef_, float(lasso_default.intercept_)
        rmse_ref = compute_regression_metrics(prepared.y_test, lasso_default.predict(prepared.X_test))["RMSE"]
    else:
        w_sel, b_sel, rmse_ref = sk_lr.coef_, float(sk_lr.intercept_), m_te_sk["RMSE"]

    pred_price, contrib_df = explain_single_prediction(
        X_user[0], w_sel, b_sel, prepared.feature_names, top_k=10
    )
    pred_price_clamped = max(0.2, pred_price)
    low_est = max(0.1, pred_price_clamped - rmse_ref)
    high_est = pred_price_clamped + rmse_ref

    res_col1, res_col2 = st.columns([1, 1.35])
    with res_col1:
        don_gia_text = ""
        if "dien_tich" in input_values and float(input_values["dien_tich"]) > 0:
            don_gia_trieu = (pred_price_clamped * 1000.0) / float(input_values["dien_tich"])
            don_gia_text = f"<br/>Đơn giá ước tính: <b>{don_gia_trieu:.1f} triệu VNĐ / m²</b>"

        st.markdown(
            f"""
            <div class="pred-box">
                <div class="sub">GIÁ NHÀ DỰ ĐOÁN ({chosen_pred_model})</div>
                <div class="price">{pred_price_clamped:.2f} Tỷ VNĐ</div>
                <div class="sub">
                    Khoảng tham khảo (±RMSE): <b>{low_est:.2f} – {high_est:.2f} Tỷ VNĐ</b>
                    {don_gia_text}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(" ")
        st.markdown("**So sánh nhanh kết quả giữa các mô hình:**")
        all_preds = [
            {"Mô hình": "scikit-learn LinearRegression", "Giá dự đoán (Tỷ VNĐ)": round(float(sk_lr.predict(X_user)[0]), 3)},
            {"Mô hình": "NumPy Gradient Descent", "Giá dự đoán (Tỷ VNĐ)": round(float(np_gd.predict(X_user)[0]), 3) if not np_gd.diverged_ else float("nan")},
            {"Mô hình": "Ridge (L2)", "Giá dự đoán (Tỷ VNĐ)": round(float(ridge_default.predict(X_user)[0]), 3)},
            {"Mô hình": "Lasso (L1)", "Giá dự đoán (Tỷ VNĐ)": round(float(lasso_default.predict(X_user)[0]), 3)},
        ]
        if c_gd is not None and not c_gd.diverged_:
            all_preds.insert(
                1,
                {"Mô hình": "C Core Gradient Descent (ctypes)", "Giá dự đoán (Tỷ VNĐ)": round(float(c_gd.predict(X_user)[0]), 3)},
            )
        st.dataframe(pd.DataFrame(all_preds), width="stretch", hide_index=True)

    with res_col2:
        st.markdown(f"**Giải thích đóng góp từng yếu tố** *(Giá cơ sở / Intercept = {b_sel:.2f} tỷ)*")
        fig_exp = px.bar(
            contrib_df.iloc[::-1],
            x="Đóng góp (Tỷ VNĐ)",
            y="Yếu tố",
            orientation="h",
            color="Đóng góp (Tỷ VNĐ)",
            color_continuous_scale="RdYlGn",
            title="Mức cộng / trừ của từng đặc trưng vào giá dự đoán",
        )
        fig_exp.update_layout(height=360)
        st.plotly_chart(fig_exp, width="stretch")


# ==============================================================================
# TAB 5: MỞ RỘNG - HỒI QUY ĐA THỨC, OVERFITTING & RIDGE / LASSO
# ==============================================================================
with tab5:
    st.subheader("5.1. Hồi quy đa thức & Hiện tượng Overfitting (Đa biến)")
    st.markdown(
        "Khi nâng bậc đa thức (`PolynomialFeatures`), số lượng đặc trưng tăng theo tổ hợp. "
        "Mô hình **OLS thường** dễ học thuộc nhiễu trên tập Train (Train RMSE giảm sâu) nhưng **Test RMSE tăng vọt** — đó là **Overfitting**. "
        "**Ridge (L2)** và **Lasso (L1)** thêm thành phần phạt độ lớn trọng số giúp kiểm soát hiện tượng này."
    )

    p_col1, p_col2, p_col3 = st.columns(3)
    with p_col1:
        max_poly_deg = st.slider("Bậc đa thức tối đa khảo sát", 2, 4, 4, 1)
    with p_col2:
        ridge_a_poly = st.select_slider(
            "Hệ số phạt Ridge (α)",
            options=[0.01, 0.1, 1.0, 5.0, 10.0, 30.0, 100.0],
            value=10.0,
        )
    with p_col3:
        lasso_a_poly = st.select_slider(
            "Hệ số phạt Lasso (α)",
            options=[0.001, 0.005, 0.01, 0.03, 0.05, 0.1, 0.2],
            value=0.03,
        )

    # Dùng các đặc trưng số thô để tạo đặc trưng đa thức gọn, rõ ràng
    num_df_clean = prepared.cleaned_df[prepared.numeric_cols].to_numpy(dtype=np.float64)
    X_tr_num = num_df_clean[prepared.train_indices]
    X_te_num = num_df_clean[prepared.test_indices]

    poly_df = evaluate_polynomial_overfitting_multivariate(
        X_tr_num,
        prepared.y_train,
        X_te_num,
        prepared.y_test,
        max_degree=max_poly_deg,
        ridge_alpha=float(ridge_a_poly),
        lasso_alpha=float(lasso_a_poly),
    )

    fig_poly = go.Figure()
    fig_poly.add_trace(go.Scatter(x=poly_df["Bậc đa thức"], y=poly_df["OLS Train RMSE"], mode="lines+markers", name="OLS Train RMSE", line=dict(dash="dot", color="#ef4444")))
    fig_poly.add_trace(go.Scatter(x=poly_df["Bậc đa thức"], y=poly_df["OLS Test RMSE"], mode="lines+markers", name="OLS Test RMSE (dễ Overfit)", line=dict(width=3, color="#dc2626")))
    fig_poly.add_trace(go.Scatter(x=poly_df["Bậc đa thức"], y=poly_df["Ridge Test RMSE"], mode="lines+markers", name=f"Ridge Test RMSE (α={ridge_a_poly})", line=dict(width=2.5, color="#2563eb")))
    fig_poly.add_trace(go.Scatter(x=poly_df["Bậc đa thức"], y=poly_df["Lasso Test RMSE"], mode="lines+markers", name=f"Lasso Test RMSE (α={lasso_a_poly})", line=dict(width=2.5, color="#16a34a")))
    fig_poly.update_layout(
        title="So sánh RMSE theo Bậc đa thức: OLS vs. Ridge vs. Lasso",
        xaxis_title="Bậc đa thức (Degree)",
        yaxis_title="RMSE (Tỷ VNĐ)",
        xaxis=dict(dtick=1),
        height=390,
    )
    st.plotly_chart(fig_poly, width="stretch")
    st.dataframe(poly_df.round(4), width="stretch", hide_index=True)

    st.divider()
    st.subheader("5.2. Trực quan hóa 2D đường cong Overfitting (Diện tích → Giá nhà)")
    main_x_col = "dien_tich" if "dien_tich" in prepared.numeric_cols else prepared.numeric_cols[0]
    sample_sub = st.slider("Số mẫu con Train dùng để minh họa đường cong 2D", 15, 60, 28, 1)
    high_deg = st.slider("Bậc đa thức cao minh họa Overfitting", 5, 14, 10, 1)

    x_all_1d = prepared.cleaned_df[main_x_col].to_numpy(dtype=np.float64)
    y_all_1d = prepared.cleaned_df[target_col].to_numpy(dtype=np.float64)
    sub_tr_idx = prepared.train_indices[:sample_sub]
    sub_te_idx = prepared.test_indices[:40]

    demo_2d = evaluate_univariate_poly_demo(
        x_all_1d[sub_tr_idx],
        y_all_1d[sub_tr_idx],
        x_all_1d[sub_te_idx],
        y_all_1d[sub_te_idx],
        degrees=[1, 2, high_deg],
        ridge_alpha=5.0,
    )

    fig_2d = go.Figure()
    fig_2d.add_trace(
        go.Scatter(
            x=x_all_1d[sub_tr_idx],
            y=y_all_1d[sub_tr_idx],
            mode="markers",
            name="Dữ liệu Train (mẫu con)",
            marker=dict(color="#1d4ed8", size=9),
        )
    )
    fig_2d.add_trace(
        go.Scatter(
            x=x_all_1d[sub_te_idx],
            y=y_all_1d[sub_te_idx],
            mode="markers",
            name="Dữ liệu Test",
            marker=dict(color="#f59e0b", symbol="diamond", size=8),
        )
    )
    fig_2d.add_trace(
        go.Scatter(
            x=demo_2d["x_grid"],
            y=demo_2d["curves"][1]["y_grid_ols"],
            mode="lines",
            name=f"Bậc 1 - Tuyến tính (Test RMSE={demo_2d['curves'][1]['test_rmse_ols']:.2f})",
            line=dict(color="#16a34a", width=2.5),
        )
    )
    fig_2d.add_trace(
        go.Scatter(
            x=demo_2d["x_grid"],
            y=demo_2d["curves"][high_deg]["y_grid_ols"],
            mode="lines",
            name=f"Bậc {high_deg} OLS - Overfit (Test RMSE={demo_2d['curves'][high_deg]['test_rmse_ols']:.2f})",
            line=dict(color="#dc2626", width=2.5, dash="dot"),
        )
    )
    fig_2d.add_trace(
        go.Scatter(
            x=demo_2d["x_grid"],
            y=demo_2d["curves"][high_deg]["y_grid_ridge"],
            mode="lines",
            name=f"Bậc {high_deg} + Ridge (Test RMSE={demo_2d['curves'][high_deg]['test_rmse_ridge']:.2f})",
            line=dict(color="#7c3aed", width=2.5),
        )
    )
    y_cap_min = float(y_all_1d.min()) - 1.5
    y_cap_max = float(y_all_1d.max()) + 2.5
    fig_2d.update_layout(
        title=f"Minh họa Overfitting bậc {high_deg} và tác dụng làm mượt của Ridge",
        xaxis_title=pretty_col(main_x_col),
        yaxis_title=pretty_col(target_col),
        yaxis=dict(range=[y_cap_min, y_cap_max]),
        height=400,
    )
    st.plotly_chart(fig_2d, width="stretch")

    st.divider()
    st.subheader("5.3. Quét siêu tham số Regularization α (Ridge L2 vs. Lasso L1)")
    sweep_deg = st.radio("Khảo sát trên không gian đặc trưng đa thức bậc:", [2, 3], horizontal=True)
    sweep_df = sweep_regularization_alpha(
        X_tr_num, prepared.y_train, X_te_num, prepared.y_test, degree=int(sweep_deg)
    )

    sw1, sw2 = st.columns(2)
    with sw1:
        fig_sw = go.Figure()
        fig_sw.add_trace(go.Scatter(x=sweep_df["alpha"], y=sweep_df["Ridge Test RMSE"], mode="lines+markers", name="Ridge (L2) Test RMSE", line=dict(color="#2563eb")))
        fig_sw.add_trace(go.Scatter(x=sweep_df["alpha"], y=sweep_df["Lasso Test RMSE"], mode="lines+markers", name="Lasso (L1) Test RMSE", line=dict(color="#16a34a")))
        fig_sw.update_xaxes(type="log", title="Hệ số phạt α (thang log)")
        fig_sw.update_yaxes(title="Test RMSE (Tỷ VNĐ)")
        fig_sw.update_layout(title="Test RMSE theo hệ số phạt α", height=360)
        st.plotly_chart(fig_sw, width="stretch")

    with sw2:
        fig_sp = go.Figure()
        fig_sp.add_trace(
            go.Scatter(
                x=sweep_df["alpha"],
                y=sweep_df["Lasso Số trọng số != 0"],
                mode="lines+markers",
                name="Số trọng số khác 0 (Lasso)",
                line=dict(color="#ea580c", width=2.5),
            )
        )
        fig_sp.add_hline(
            y=int(sweep_df["Tổng số đặc trưng"].iloc[0]),
            line_dash="dash",
            annotation_text=f"Tổng số đặc trưng = {int(sweep_df['Tổng số đặc trưng'].iloc[0])}",
        )
        fig_sp.update_xaxes(type="log", title="Hệ số phạt α (thang log)")
        fig_sp.update_yaxes(title="Số đặc trưng được giữ lại")
        fig_sp.update_layout(title="Khả năng chọn lọc đặc trưng (Sparsity) của Lasso (L1)", height=360)
        st.plotly_chart(fig_sp, width="stretch")


# ==============================================================================
# TAB 6: MỞ RỘNG - LÕI C (CTYPES) & BENCHMARK TỐC ĐỘ
# ==============================================================================
with tab6:
    st.subheader("6.1. Kiến trúc gọi lõi thuật toán C từ Python qua `ctypes`")
    st.markdown(
        """
        - **Mã nguồn C:** `src/c_core/gd_core.c` — Cài đặt toàn bộ vòng lặp Batch Gradient Descent bằng C thuần (truy cập bộ nhớ liên tiếp row-major, biên dịch tối ưu `-O2 / /O2`).
        - **Cầu nối Python:** `src/c_core/c_gd_wrapper.py` — Truyền trực tiếp con trỏ bộ nhớ mảng NumPy `float64` (`np.ascontiguousarray`) sang hàm C `gd_fit(...)` mà không cần sao chép dữ liệu thừa.
        - **Mục đích:** Loại bỏ chi phí thông dịch vòng lặp Python (`for it in range(n_iters)`) và tối ưu bộ nhớ đệm CPU khi huấn luyện dữ liệu lớn.
        """
    )

    if not is_c_library_available():
        st.warning("Thư viện C chưa được biên dịch. Bấm nút bên dưới để biên dịch tự động:")
        if st.button("🔨 Biên dịch gd_core.c ngay", type="primary"):
            try:
                built = build_c_library()
                st.success(f"Biên dịch thành công: {built}")
                st.rerun()
            except Exception as exc:
                st.error(f"Lỗi biên dịch: {exc}")
    else:
        st.success(f"Đã nạp thành công thư viện động: `{get_c_library_path()}`")

        st.subheader("6.2. Chạy Benchmark tốc độ: C (`ctypes`) vs. NumPy vs. `scikit-learn`")
        b1, b2, b3, b4 = st.columns(4)
        with b1:
            bench_n = st.select_slider("Số mẫu (N)", options=[500, 2000, 5000, 10000, 25000, 50000], value=10000)
        with b2:
            bench_d = st.select_slider("Số đặc trưng (d)", options=[5, 10, 20, 40, 60], value=20)
        with b3:
            bench_iters = st.select_slider("Số vòng lặp GD", options=[200, 500, 1000, 2000, 3000], value=1000)
        with b4:
            bench_repeats = st.slider("Số lần lặp đo trung vị", 1, 5, 3)

        if st.button("🚀 Chạy Benchmark ngay", type="primary"):
            with st.spinner("Đang đo hiệu năng C (ctypes) vs. NumPy vs. scikit-learn..."):
                bench = run_c_vs_numpy_benchmark(
                    n_samples=int(bench_n),
                    n_features=int(bench_d),
                    n_iters=int(bench_iters),
                    learning_rate=0.05,
                    n_repeats=int(bench_repeats),
                )
            st.session_state["last_benchmark"] = bench

        # Chạy sẵn 1 lần nhẹ khi mở tab nếu chưa có kết quả
        if "last_benchmark" not in st.session_state:
            st.session_state["last_benchmark"] = run_c_vs_numpy_benchmark(
                n_samples=5000, n_features=20, n_iters=600, learning_rate=0.05, n_repeats=2
            )

        bench = st.session_state["last_benchmark"]

        bm1, bm2, bm3, bm4 = st.columns(4)
        bm1.metric("C Core (ctypes)", f"{bench['c_time_ms']:.2f} ms")
        bm2.metric("NumPy GD", f"{bench['numpy_time_ms']:.2f} ms")
        bm3.metric("Hệ số tăng tốc (C / NumPy)", f"{bench['speedup_c_vs_numpy']:.2f}×")
        bm4.metric("Sai lệch trọng số tối đa", f"{bench['max_weight_diff']:.2e}")

        bench_df = pd.DataFrame(
            {
                "Phương pháp": [
                    "C Core Gradient Descent (ctypes)",
                    "NumPy Gradient Descent",
                    "scikit-learn LinearRegression (SVD)",
                ],
                "Thời gian chạy (ms)": [
                    bench["c_time_ms"],
                    bench["numpy_time_ms"],
                    bench["sklearn_time_ms"],
                ],
            }
        )
        fig_bench = px.bar(
            bench_df,
            x="Phương pháp",
            y="Thời gian chạy (ms)",
            text=bench_df["Thời gian chạy (ms)"].map(lambda v: f"{v:.2f} ms"),
            color="Phương pháp",
            color_discrete_sequence=["#16a34a", "#2563eb", "#7c3aed"],
            title=(
                f"Benchmark thời gian huấn luyện "
                f"(N = {bench['n_samples']:,}, d = {bench['n_features']}, {bench['n_iters']} vòng lặp)"
            ),
        )
        fig_bench.update_traces(textposition="outside")
        fig_bench.update_layout(height=390, showlegend=False)
        st.plotly_chart(fig_bench, width="stretch")

        st.info(
            f"**Kiểm chứng tính đúng đắn:** Trọng số thu được từ lõi C (`ctypes`) và bản tự cài đặt NumPy khớp nhau đến sai số dấu phẩy động "
            f"`{bench['max_weight_diff']:.2e}` (bias lệch `{bench['bias_diff']:.2e}`), chứng minh cả hai cài đặt cho kết quả toán học tương đương hoàn toàn."
        )

    with st.expander("📄 Xem mã nguồn lõi C (`src/c_core/gd_core.c`)"):
        c_src_path = ROOT_DIR / "src" / "c_core" / "gd_core.c"
        if c_src_path.exists():
            st.code(c_src_path.read_text(encoding="utf-8"), language="c")
