"""
Sinh toàn bộ bộ hình ảnh biểu đồ chất lượng cao (300 DPI), các lược đồ thiết kế,
logo Đại học Trà Vinh và xuất file JSON số liệu thực nghiệm (experiment_stats.json)
để chèn trực tiếp vào quyển báo cáo Word chuẩn TVU.
"""

import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Arc, Circle
import numpy as np
import pandas as pd
import seaborn as sns

REPO_ROOT = Path(__file__).resolve().parent.parent
SCR_DIR = REPO_ROOT / "scr"
FIG_DIR = SCR_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

if str(SCR_DIR) not in sys.path:
    sys.path.insert(0, str(SCR_DIR))

from src.preprocessing import analyze_dataset, preprocess_housing_data
from src.custom_gd import NumpyGradientDescentRegressor, experiment_learning_rates
from src.c_core.c_gd_wrapper import CGradientDescentRegressor, run_c_vs_numpy_benchmark
from src.models import (
    train_sklearn_linear,
    train_ridge_lasso_models,
    evaluate_polynomial_overfitting_multivariate,
    evaluate_univariate_poly_demo,
    sweep_regularization_alpha,
)
from src.evaluation import (
    compute_regression_metrics,
    build_feature_importance_df,
    explain_single_prediction,
)

# Thiết lập font tiếng Việt sạch sẽ cho toàn bộ biểu đồ
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.9
sns.set_theme(style="whitegrid", font="DejaVu Sans")

COL_VI = {
    "dien_tich": "Diện tích (m²)",
    "so_phong_ngu": "Số phòng ngủ",
    "so_phong_wc": "Số WC",
    "so_tang": "Số tầng",
    "mat_tien_m": "Mặt tiền (m)",
    "khoang_cach_trung_tam_km": "Khoảng cách TT (km)",
    "nam_xay_dung": "Năm xây dựng",
    "gia_ty_vnd": "Giá bán (Tỷ VNĐ)",
}


def draw_tvu_logo(out_path: Path) -> None:
    """Vẽ logo tròn đặc trưng của Trường Đại học Trà Vinh độ phân giải cao cho trang bìa."""
    fig, ax = plt.subplots(figsize=(4.2, 4.2), dpi=300)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal")
    ax.axis("off")

    blue = "#083a8c"

    # Vòng tròn viền ngoài và nền trong
    outer = Circle((0, 0), 1.05, facecolor="white", edgecolor=blue, linewidth=4.0)
    inner = Circle((0, 0), 0.72, facecolor=blue, edgecolor="white", linewidth=2.0)
    ax.add_patch(outer)
    ax.add_patch(inner)

    # 3 đường sóng ngang phía dưới bên trong vòng tròn xanh
    for y_pos, half_w in [(-0.42, 0.56), (-0.52, 0.48), (-0.61, 0.36)]:
        ax.plot([-half_w, half_w], [y_pos, y_pos], color="white", linewidth=3.2, solid_capstyle="round")

    # 3 cung cầu vồng phía trên bên trong vòng tròn xanh
    for r_arc in [0.60, 0.50, 0.40]:
        arc = Arc(
            (-0.08, 0.08),
            width=2 * r_arc,
            height=1.7 * r_arc,
            angle=0,
            theta1=18,
            theta2=162,
            color="white",
            linewidth=2.8,
        )
        ax.add_patch(arc)

    # Đường lượn sóng cánh đồng bên phải + chữ TVU trắng đậm
    t = np.linspace(-0.70, 0.70, 200)
    wave_y = -0.05 + 0.22 * np.sin((t + 0.15) * 2.5)
    mask = (t**2 + wave_y**2) <= 0.71**2
    ax.plot(t[mask], wave_y[mask], color="white", linewidth=2.6)

    ax.text(
        0.0,
        -0.14,
        "T V U",
        color="white",
        fontsize=34,
        fontweight="bold",
        ha="center",
        va="center",
        family="DejaVu Sans",
    )

    # Chữ cong trên: ĐẠI HỌC TRÀ VINH
    top_text = "ĐẠI HỌC TRÀ VINH"
    angles_top = np.linspace(148, 32, len(top_text))
    for ch, ang in zip(top_text, angles_top):
        rad = np.deg2rad(ang)
        x = 0.885 * np.cos(rad)
        y = 0.885 * np.sin(rad)
        ax.text(
            x, y, ch,
            color=blue,
            fontsize=13.5,
            fontweight="bold",
            ha="center",
            va="center",
            rotation=ang - 90,
        )

    # Chữ cong dưới: TRA VINH UNIVERSITY
    bot_text = "TRA VINH UNIVERSITY"
    angles_bot = np.linspace(210, 330, len(bot_text))
    for ch, ang in zip(bot_text, angles_bot):
        rad = np.deg2rad(ang)
        x = 0.895 * np.cos(rad)
        y = 0.895 * np.sin(rad)
        ax.text(
            x, y, ch,
            color=blue,
            fontsize=11.0,
            fontweight="bold",
            ha="center",
            va="center",
            rotation=ang + 90,
        )

    fig.savefig(out_path, dpi=300, bbox_inches="tight", transparent=True)
    plt.close(fig)


def draw_box(ax, x, y, w, h, text, fc="#e0f2fe", ec="#0284c7", fontsize=9.5, bold=False, text_color="#0f172a"):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=fc, edgecolor=ec, linewidth=1.6,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color=text_color,
    )


def draw_arrow(ax, x1, y1, x2, y2, label="", color="#334155", rad=0.0):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>",
        mutation_scale=13,
        linewidth=1.4,
        color=color,
        connectionstyle=f"arc3,rad={rad}",
    )
    ax.add_patch(arr)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.025, label, ha="center", va="bottom", fontsize=8.2, color="#1e293b",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


def draw_usecase_diagram(out_path: Path) -> None:
    """Hình 3.1: Lược đồ Use Case tổng quát của hệ thống."""
    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    # Khung hệ thống
    sys_box = FancyBboxPatch(
        (2.3, 0.35), 7.3, 5.7,
        boxstyle="round,pad=0.05,rounding_size=0.15",
        facecolor="#f8fafc", edgecolor="#1e3a8a", linewidth=2.0,
    )
    ax.add_patch(sys_box)
    ax.text(5.95, 5.82, "HỆ THỐNG DỰ ĐOÁN GIÁ NHÀ ĐẤT (STREAMLIT + NUMPY + C/CTYPES)",
            ha="center", va="center", fontsize=11, fontweight="bold", color="#1e3a8a")

    # Actor: Người dùng / Chuyên viên
    ax.add_patch(Circle((0.95, 4.15), 0.25, facecolor="#dbeafe", edgecolor="#1e40af", linewidth=1.8))
    ax.plot([0.95, 0.95], [3.90, 3.15], color="#1e40af", linewidth=2.0)
    ax.plot([0.55, 1.35], [3.65, 3.65], color="#1e40af", linewidth=2.0)
    ax.plot([0.95, 0.65], [3.15, 2.55], color="#1e40af", linewidth=2.0)
    ax.plot([0.95, 1.25], [3.15, 2.55], color="#1e40af", linewidth=2.0)
    ax.text(0.95, 2.25, "Người dùng /\nSinh viên /\nGiảng viên", ha="center", va="top",
            fontsize=9.5, fontweight="bold", color="#0f172a")

    usecases = [
        (4.5, 5.15, "UC1: Khám phá dữ liệu (EDA)\n& Tải lên file CSV tùy chỉnh"),
        (4.5, 4.20, "UC2: Cấu hình tiền xử lý\n(IQR Outliers, One-Hot, Scaler)"),
        (4.5, 3.25, "UC3: Huấn luyện Gradient Descent\n& Thử nghiệm Learning Rate"),
        (4.5, 2.30, "UC4: Đánh giá MAE, RMSE, R²\n& Đối chiếu scikit-learn"),
        (4.5, 1.35, "UC5: Nhập thông tin nhà\n& Nhận giá dự đoán + Giải thích"),
        (8.05, 3.70, "UC6: Khảo sát Đa thức,\nOverfitting & Ridge/Lasso"),
        (8.05, 2.15, "UC7: Biên dịch lõi C (ctypes)\n& Chạy Benchmark tốc độ"),
    ]

    for cx, cy, label in usecases:
        ell = patches.Ellipse((cx, cy), width=3.1, height=0.72, facecolor="#e0f2fe", edgecolor="#0369a1", linewidth=1.5)
        ax.add_patch(ell)
        ax.text(cx, cy, label, ha="center", va="center", fontsize=8.5, color="#0f172a", fontweight="medium")
        if cx < 6.0:
            ax.plot([1.45, cx - 1.55], [3.55, cy], color="#475569", linewidth=1.2)
        else:
            ax.plot([1.45, 2.55], [3.55, 3.55], color="#475569", linewidth=0.0)

    # Nối mở rộng <<extend>> từ UC3/UC4 sang UC6 và UC7
    draw_arrow(ax, 6.05, 3.30, 6.50, 3.65, label="<<extend>>", color="#0d9488")
    draw_arrow(ax, 6.05, 2.30, 6.50, 2.18, label="<<extend>>", color="#0d9488")

    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def draw_architecture_diagram(out_path: Path) -> None:
    """Hình 3.2: Sơ đồ kiến trúc tổng thể hệ thống."""
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    ax.text(5.25, 5.75, "KIẾN TRÚC PHÂN TẦNG HỆ THỐNG DỰ ĐOÁN GIÁ NHÀ ĐẤT",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color="#0f172a")

    # Tầng 1: Dữ liệu
    draw_box(ax, 0.4, 4.55, 9.7, 0.9, "", fc="#f1f5f9", ec="#64748b")
    ax.text(0.6, 5.25, "TẦNG 1: DỮ LIỆU ĐẦU VÀO", fontsize=8.5, fontweight="bold", color="#475569")
    draw_box(ax, 0.7, 4.68, 4.1, 0.48, "Bộ dữ liệu nhà đất Trà Vinh\n(scr/data/nha_dat_tra_vinh.csv - 500 mẫu)", fc="#dbeafe", ec="#2563eb", fontsize=8.5)
    draw_box(ax, 5.4, 4.68, 4.3, 0.48, "Tải lên dữ liệu CSV tùy chỉnh\n(Tự động nhận diện cột số & phân loại)", fc="#dbeafe", ec="#2563eb", fontsize=8.5)

    # Tầng 2: Tiền xử lý
    draw_box(ax, 0.4, 3.25, 9.7, 0.92,
             "TẦNG 2: KHÁM PHÁ & TIỀN XỬ LÝ DỮ LIỆU (scr/src/preprocessing.py)\n"
             "Phân tích EDA • Điền thiếu Median/Mode • Lọc ngoại lai IQR • One-Hot Encoding • Chia Train/Test • Standard/MinMax Scaler",
             fc="#ecfeff", ec="#0891b2", fontsize=8.8, bold=False)

    # Tầng 3: Lõi thuật toán (3 khối song song)
    draw_box(ax, 0.4, 1.65, 3.0, 1.22,
             "Lõi NumPy GD (Tự cài đặt)\n(scr/src/custom_gd.py)\nBatch GD • MSE Loss\nThử nghiệm Learning Rate",
             fc="#dcfce7", ec="#16a34a", fontsize=8.4)
    draw_box(ax, 3.75, 1.65, 3.0, 1.22,
             "Lõi C thuần & ctypes\n(gd_core.c → gd_core.dll)\nTối ưu /O2 /MT • Row-major\nBenchmark tốc độ",
             fc="#fef9c3", ec="#ca8a04", fontsize=8.4)
    draw_box(ax, 7.1, 1.65, 3.0, 1.22,
             "Mô hình scikit-learn\n(scr/src/models.py)\nLinearRegression (SVD)\nPolynomial • Ridge • Lasso",
             fc="#f3e8ff", ec="#9333ea", fontsize=8.4)

    # Tầng 4: Đánh giá & Giao diện
    draw_box(ax, 0.4, 0.25, 4.5, 1.0,
             "TẦNG 4A: ĐÁNH GIÁ & GIẢI THÍCH\n(scr/src/evaluation.py)\nMAE • RMSE • R² • MAPE • Đóng góp w·x",
             fc="#fee2e2", ec="#dc2626", fontsize=8.5)
    draw_box(ax, 5.2, 0.25, 4.9, 1.0,
             "TẦNG 4B: GIAO DIỆN WEB TƯƠNG TÁC\n(scr/app.py - Streamlit 6 Tab + Plotly)\nEDA • GD • Đánh giá • Demo • Đa thức • Benchmark",
             fc="#e0e7ff", ec="#4338ca", fontsize=8.5)

    # Mũi tên liên kết giữa các tầng
    draw_arrow(ax, 5.25, 4.55, 5.25, 4.18)
    draw_arrow(ax, 1.9, 3.25, 1.9, 2.88)
    draw_arrow(ax, 5.25, 3.25, 5.25, 2.88)
    draw_arrow(ax, 8.6, 3.25, 8.6, 2.88)
    draw_arrow(ax, 1.9, 1.65, 2.2, 1.26)
    draw_arrow(ax, 5.25, 1.65, 3.5, 1.26)
    draw_arrow(ax, 8.6, 1.65, 7.5, 1.26)
    draw_arrow(ax, 4.9, 0.75, 5.2, 0.75)

    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def draw_pipeline_diagram(out_path: Path) -> None:
    """Hình 3.3: Sơ đồ luồng tiền xử lý & huấn luyện chống Data Leakage."""
    fig, ax = plt.subplots(figsize=(10.5, 4.3), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 4.4)
    ax.axis("off")

    ax.text(5.3, 4.12, "LUỒNG TIỀN XỬ LÝ & CHỐNG RÒ RỈ DỮ LIỆU (DATA LEAKAGE PREVENTION)",
            ha="center", va="center", fontsize=10.8, fontweight="bold", color="#0f172a")

    # Hàng trên: xử lý chung trước khi chia
    draw_box(ax, 0.2, 2.75, 1.8, 0.9, "Dữ liệu thô\n(500 mẫu,\n11 cột)", fc="#f1f5f9", ec="#475569", fontsize=8.5, bold=True)
    draw_box(ax, 2.35, 2.75, 2.0, 0.9, "Điền giá trị thiếu\nMedian (số)\nMode (phân loại)", fc="#e0f2fe", ec="#0284c7", fontsize=8.5)
    draw_box(ax, 4.7, 2.75, 1.9, 0.9, "Lọc ngoại lai\n1.5 × IQR\n(còn 475 mẫu)", fc="#e0f2fe", ec="#0284c7", fontsize=8.5)
    draw_box(ax, 6.95, 2.75, 1.75, 0.9, "One-Hot\nEncoding\n(23 đặc trưng)", fc="#e0f2fe", ec="#0284c7", fontsize=8.5)
    draw_box(ax, 9.0, 2.75, 1.4, 0.9, "Chia\nTrain 80%\nTest 20%", fc="#fef3c7", ec="#d97706", fontsize=8.5, bold=True)

    draw_arrow(ax, 2.0, 3.2, 2.35, 3.2)
    draw_arrow(ax, 4.35, 3.2, 4.7, 3.2)
    draw_arrow(ax, 6.6, 3.2, 6.95, 3.2)
    draw_arrow(ax, 8.7, 3.2, 9.0, 3.2)

    # Nhánh dưới: Fit scaler CHỈ trên Train, transform lên cả Train và Test
    draw_box(ax, 0.7, 0.65, 2.7, 1.15,
             "Tập Train (380 mẫu)\nfit_scaler() → μ_train, σ_train\ntransform() → X_train chuẩn",
             fc="#dcfce7", ec="#16a34a", fontsize=8.4)
    draw_box(ax, 4.1, 0.65, 2.7, 1.15,
             "Tập Test (95 mẫu)\nCHỈ gọi apply_scaler()\ndùng μ_train, σ_train",
             fc="#fee2e2", ec="#dc2626", fontsize=8.4)
    draw_box(ax, 7.5, 0.65, 2.8, 1.15,
             "Huấn luyện & Đánh giá\nNumPy GD • C Core • sklearn\nMAE • RMSE • R² • MAPE",
             fc="#e0e7ff", ec="#4338ca", fontsize=8.4, bold=True)

    draw_arrow(ax, 9.7, 2.75, 2.05, 1.82, rad=-0.08, color="#16a34a")
    draw_arrow(ax, 9.7, 2.75, 5.45, 1.82, rad=-0.05, color="#dc2626")
    draw_arrow(ax, 3.4, 1.22, 4.1, 1.22, label="μ, σ", color="#0f766e")
    draw_arrow(ax, 6.8, 1.22, 7.5, 1.22)

    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def draw_sequence_diagram(out_path: Path) -> None:
    """Hình 3.4: Sơ đồ tuần tự cho chức năng Dự đoán giá nhà đất & Giải thích."""
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    ax.text(5.3, 5.38, "SƠ ĐỒ TUẦN TỰ: CHỨC NĂNG DỰ ĐOÁN GIÁ NHÀ ĐẤT & GIẢI THÍCH YẾU TỐ",
            ha="center", va="center", fontsize=10.5, fontweight="bold", color="#0f172a")

    lifelines = [
        (1.1, "Người dùng"),
        (3.3, "Giao diện\nStreamlit (Tab 4)"),
        (5.6, "PreparedData\n(preprocessing.py)"),
        (7.7, "Mô hình\n(NumPy/C/sklearn)"),
        (9.6, "Evaluation\n(evaluation.py)"),
    ]
    for lx, title in lifelines:
        draw_box(ax, lx - 0.85, 4.55, 1.7, 0.55, title, fc="#dbeafe", ec="#1d4ed8", fontsize=8.3, bold=True)
        ax.plot([lx, lx], [0.35, 4.55], linestyle="--", color="#64748b", linewidth=1.2)

    steps = [
        (1.1, 3.3, 4.05, "1. Nhập diện tích, số phòng, vị trí Trà Vinh, đường, pháp lý"),
        (3.3, 5.6, 3.45, "2. transform_dataframe(user_df) → One-Hot + Scaler"),
        (5.6, 3.3, 2.95, "3. Trả về vector đặc trưng chuẩn hóa X_user (1×23)"),
        (3.3, 7.7, 2.40, "4. predict(X_user) (gọi gd_predict hoặc X@w + b)"),
        (7.7, 3.3, 1.90, "5. Trả về giá dự đoán ŷ (Tỷ VNĐ) & trọng số w, b"),
        (3.3, 9.6, 1.38, "6. explain_single_prediction(X_user, w, b)"),
        (9.6, 3.3, 0.92, "7. Trả về bảng đóng góp từng yếu tố (w_j · x_j)"),
        (3.3, 1.1, 0.48, "8. Hiển thị giá dự đoán, khoảng ±RMSE & biểu đồ đóng góp"),
    ]
    for x1, x2, y, lbl in steps:
        arr = FancyArrowPatch((x1, y), (x2, y), arrowstyle="-|>", mutation_scale=12,
                              linewidth=1.4, color="#0f172a" if x2 > x1 else "#0369a1")
        ax.add_patch(arr)
        ax.text((x1 + x2) / 2, y + 0.08, lbl, ha="center", va="bottom", fontsize=7.9, color="#0f172a",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85))

    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    # 0. Vẽ Logo TVU và 4 sơ đồ thiết kế Chương 3
    draw_tvu_logo(FIG_DIR / "tvu_logo.png")
    draw_usecase_diagram(FIG_DIR / "fig_3_1_usecase.png")
    draw_architecture_diagram(FIG_DIR / "fig_3_2_architecture.png")
    draw_pipeline_diagram(FIG_DIR / "fig_3_3_pipeline.png")
    draw_sequence_diagram(FIG_DIR / "fig_3_4_sequence.png")

    # 1. Đọc dữ liệu và chạy toàn bộ thực nghiệm
    raw_df = pd.read_csv(SCR_DIR / "data" / "nha_dat_tra_vinh.csv")
    eda = analyze_dataset(raw_df)
    prep = preprocess_housing_data(raw_df, remove_outliers=True, scaler_type="standard", test_size=0.2, random_state=42)
    clean_df = prep.cleaned_df

    # Hình 4.1: Phân phối giá trước và sau lọc ngoại lai IQR
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    sns.histplot(raw_df["gia_ty_vnd"].dropna(), bins=30, kde=True, color="#ef4444", ax=axes[0])
    axes[0].set_title(f"Trước lọc ngoại lai (n = {len(raw_df)}, max = {raw_df['gia_ty_vnd'].max():.2f} tỷ)", fontsize=10, fontweight="bold")
    axes[0].set_xlabel("Giá bán (Tỷ VNĐ)")
    axes[0].set_ylabel("Số lượng mẫu")

    sns.histplot(clean_df["gia_ty_vnd"], bins=26, kde=True, color="#0284c7", ax=axes[1])
    axes[1].set_title(f"Sau lọc 1.5×IQR (n = {len(clean_df)}, max = {clean_df['gia_ty_vnd'].max():.2f} tỷ)", fontsize=10, fontweight="bold")
    axes[1].set_xlabel("Giá bán (Tỷ VNĐ)")
    axes[1].set_ylabel("Số lượng mẫu")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_1_eda_price_dist.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.2: Diện tích vs Giá bán và Boxplot theo 12 khu vực Trà Vinh
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=300)
    sns.scatterplot(
        data=clean_df, x="dien_tich", y="gia_ty_vnd", hue="loai_duong",
        alpha=0.78, s=42, palette="viridis", ax=axes[0]
    )
    axes[0].set_title("Quan hệ Diện tích và Giá bán theo Loại đường", fontsize=10, fontweight="bold")
    axes[0].set_xlabel("Diện tích (m²)")
    axes[0].set_ylabel("Giá bán (Tỷ VNĐ)")
    axes[0].legend(title="Loại đường", fontsize=7.5, title_fontsize=8)

    order_vt = clean_df.groupby("vi_tri")["gia_ty_vnd"].median().sort_values(ascending=False).index
    sns.boxplot(data=clean_df, y="vi_tri", x="gia_ty_vnd", order=order_vt, color="#38bdf8", ax=axes[1])
    axes[1].set_title("Phân bố giá nhà theo 12 khu vực tại Trà Vinh", fontsize=10, fontweight="bold")
    axes[1].set_xlabel("Giá bán (Tỷ VNĐ)")
    axes[1].set_ylabel("")
    axes[1].tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_2_eda_area_location.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.3: Ma trận tương quan Pearson
    corr_cols = prep.numeric_cols + ["gia_ty_vnd"]
    corr_mat = clean_df[corr_cols].corr()
    labels_vi = [COL_VI.get(c, c) for c in corr_cols]
    fig, ax = plt.subplots(figsize=(8.2, 6.2), dpi=300)
    sns.heatmap(
        corr_mat, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1,
        xticklabels=labels_vi, yticklabels=labels_vi, square=True, linewidths=0.5, ax=ax
    )
    ax.set_title("Ma trận tương quan Pearson giữa các thuộc tính số và Giá bán", fontsize=11, fontweight="bold", pad=12)
    plt.xticks(rotation=32, ha="right", fontsize=8.8)
    plt.yticks(rotation=0, fontsize=8.8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_3_eda_corr_heatmap.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # 2. Huấn luyện các mô hình chính
    np_gd = NumpyGradientDescentRegressor(learning_rate=0.05, n_iters=1200).fit(prep.X_train, prep.y_train)
    c_gd = CGradientDescentRegressor(learning_rate=0.05, n_iters=1200).fit(prep.X_train, prep.y_train)
    sk_lr, sk_time = train_sklearn_linear(prep.X_train, prep.y_train)
    rl = train_ridge_lasso_models(prep.X_train, prep.y_train, alpha_ridge=2.0, alpha_lasso=0.01)
    ridge_m, lasso_m = rl["ridge"], rl["lasso"]

    m_tr_np = compute_regression_metrics(prep.y_train, np_gd.predict(prep.X_train))
    m_te_np = compute_regression_metrics(prep.y_test, np_gd.predict(prep.X_test))
    m_tr_c = compute_regression_metrics(prep.y_train, c_gd.predict(prep.X_train))
    m_te_c = compute_regression_metrics(prep.y_test, c_gd.predict(prep.X_test))
    m_tr_sk = compute_regression_metrics(prep.y_train, sk_lr.predict(prep.X_train))
    m_te_sk = compute_regression_metrics(prep.y_test, sk_lr.predict(prep.X_test))
    m_te_ridge = compute_regression_metrics(prep.y_test, ridge_m.predict(prep.X_test))
    m_te_lasso = compute_regression_metrics(prep.y_test, lasso_m.predict(prep.X_test))

    # Hình 4.4: Đường cong hàm mất mát MSE
    sk_train_mse = float(np.mean((sk_lr.predict(prep.X_train) - prep.y_train) ** 2))
    fig, ax = plt.subplots(figsize=(8.8, 4.3), dpi=300)
    iters = np.arange(1, len(np_gd.loss_history_) + 1)
    ax.plot(iters, np_gd.loss_history_, label="NumPy Gradient Descent (α = 0.05)", color="#2563eb", linewidth=2.4)
    ax.plot(iters, c_gd.loss_history_, label="C Core (ctypes) GD (α = 0.05)", color="#16a34a", linestyle=":", linewidth=2.4)
    ax.axhline(sk_train_mse, color="#dc2626", linestyle="--", linewidth=1.6, label=f"scikit-learn LinearRegression MSE = {sk_train_mse:.4f}")
    ax.set_title("Đường cong hội tụ hàm mất mát MSE qua 1.200 vòng lặp", fontsize=11, fontweight="bold")
    ax.set_xlabel("Vòng lặp (Iteration)")
    ax.set_ylabel("MSE Loss (Tỷ VNĐ²)")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_4_gd_loss_convergence.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.5: Thử nghiệm Learning Rate & Chuẩn hóa dữ liệu
    lr_list = [0.001, 0.005, 0.02, 0.05, 0.15, 0.5]
    lr_res = experiment_learning_rates(prep.X_train, prep.y_train, prep.X_test, prep.y_test, lr_list, n_iters=800)

    scaling_summary = []
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
    for lr_v, info in lr_res.items():
        if not info["diverged"] and info["loss_history"]:
            axes[0].plot(info["loss_history"], label=f"α = {lr_v} (RMSE={info['test_rmse']:.3f})", linewidth=1.8)
    axes[0].set_title("So sánh đường cong hội tụ theo Learning Rate", fontsize=10, fontweight="bold")
    axes[0].set_xlabel("Vòng lặp")
    axes[0].set_ylabel("MSE Loss")
    axes[0].legend(fontsize=8)

    for lbl_s, key_s, col_s in [
        ("Không chuẩn hóa (Raw)", "none", "#dc2626"),
        ("MinMaxScaler ([0, 1])", "minmax", "#f59e0b"),
        ("StandardScaler (Z-score)", "standard", "#16a34a"),
    ]:
        ps = preprocess_housing_data(raw_df, remove_outliers=True, scaler_type=key_s, test_size=0.2, random_state=42)
        gds = NumpyGradientDescentRegressor(learning_rate=0.05, n_iters=600).fit(ps.X_train, ps.y_train)
        if not gds.diverged_ and gds.loss_history_:
            ms = compute_regression_metrics(ps.y_test, gds.predict(ps.X_test))
            axes[1].plot(gds.loss_history_, label=f"{lbl_s} (RMSE={ms['RMSE']:.3f})", color=col_s, linewidth=2.0)
            scaling_summary.append({
                "scaler": lbl_s, "diverged": False, "completed_iters": gds.completed_iters_,
                "final_loss": gds.loss_history_[-1], "test_rmse": ms["RMSE"], "test_r2": ms["R2"]
            })
        else:
            scaling_summary.append({
                "scaler": lbl_s, "diverged": True, "completed_iters": gds.completed_iters_,
                "final_loss": None, "test_rmse": None, "test_r2": None
            })
    axes[1].set_title("Ảnh hưởng chuẩn hóa dữ liệu (cùng α = 0.05)", fontsize=10, fontweight="bold")
    axes[1].set_xlabel("Vòng lặp")
    axes[1].set_ylabel("MSE Loss")
    axes[1].legend(fontsize=8.2)
    axes[1].text(0.45, 0.55, "Lưu ý: Dữ liệu Raw\nphân kỳ ngay vòng 2\ndo lệch thang đo!",
                 transform=axes[1].transAxes, fontsize=8.3, color="#b91c1c",
                 bbox=dict(boxstyle="round,pad=0.35", fc="#fee2e2", ec="#dc2626"))
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_5_lr_and_scaling.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.6: Actual vs Predicted và Phân phối Residuals
    y_pred_test = np_gd.predict(prep.X_test)
    residuals = prep.y_test - y_pred_test
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=300)
    lims = [min(prep.y_test.min(), y_pred_test.min()) - 0.2, max(prep.y_test.max(), y_pred_test.max()) + 0.2]
    axes[0].scatter(prep.y_test, y_pred_test, alpha=0.8, color="#0284c7", edgecolor="white", s=52, label="Mẫu tập Test (n = 95)")
    axes[0].plot(lims, lims, "r--", linewidth=1.8, label="Đường lý tưởng y = x")
    axes[0].set_xlim(lims)
    axes[0].set_ylim(lims)
    axes[0].set_title(f"Giá thực tế vs. Giá dự đoán (R² = {m_te_np['R2']:.4f})", fontsize=10, fontweight="bold")
    axes[0].set_xlabel("Giá thực tế (Tỷ VNĐ)")
    axes[0].set_ylabel("Giá dự đoán (Tỷ VNĐ)")
    axes[0].legend(fontsize=8.5)

    sns.histplot(residuals, bins=22, kde=True, color="#7c3aed", ax=axes[1])
    axes[1].axvline(0, color="#111827", linestyle="--", linewidth=1.5)
    axes[1].set_title(f"Phân phối phần dư Residuals (Mean = {residuals.mean():.3f}, Std = {residuals.std():.3f})", fontsize=10, fontweight="bold")
    axes[1].set_xlabel("Sai số dự đoán: Thực tế − Dự đoán (Tỷ VNĐ)")
    axes[1].set_ylabel("Tần suất")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_6_actual_vs_pred_residuals.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.7: Top 15 trọng số đặc trưng
    imp_df = build_feature_importance_df(prep.feature_names, np_gd.weights_)
    top15 = imp_df.head(15).iloc[::-1]
    colors_imp = ["#16a34a" if v >= 0 else "#dc2626" for v in top15["Trọng số (w)"]]
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    ax.barh(top15["Đặc trưng"], top15["Trọng số (w)"], color=colors_imp, edgecolor="#1e293b", linewidth=0.5)
    ax.axvline(0, color="#0f172a", linewidth=1.0)
    ax.set_title("Top 15 đặc trưng có trọng số lớn nhất (Mô hình NumPy GD sau StandardScaler)", fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Trọng số hồi quy w (Tỷ VNĐ / độ lệch chuẩn)")
    ax.tick_params(axis="y", labelsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_7_feature_importance.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.8: Hồi quy đa thức & Overfitting (Đa biến + 2D)
    X_num = clean_df[prep.numeric_cols].to_numpy(dtype=np.float64)
    poly_df = evaluate_polynomial_overfitting_multivariate(
        X_num[prep.train_indices], prep.y_train,
        X_num[prep.test_indices], prep.y_test,
        max_degree=4, ridge_alpha=10.0, lasso_alpha=0.03
    )

    x_1d = clean_df["dien_tich"].to_numpy(dtype=np.float64)
    y_1d = clean_df["gia_ty_vnd"].to_numpy(dtype=np.float64)
    sub_tr = prep.train_indices[:28]
    sub_te = prep.test_indices[:40]
    demo2d = evaluate_univariate_poly_demo(x_1d[sub_tr], y_1d[sub_tr], x_1d[sub_te], y_1d[sub_te], [1, 10], ridge_alpha=5.0)

    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.4), dpi=300)
    axes[0].plot(poly_df["Bậc đa thức"], poly_df["OLS Train RMSE"], "o--", color="#ef4444", label="OLS Train RMSE")
    axes[0].plot(poly_df["Bậc đa thức"], poly_df["OLS Test RMSE"], "s-", color="#b91c1c", linewidth=2.4, label="OLS Test RMSE (Overfit)")
    axes[0].plot(poly_df["Bậc đa thức"], poly_df["Ridge Test RMSE"], "^-", color="#2563eb", linewidth=2.2, label="Ridge Test RMSE (α=10)")
    axes[0].plot(poly_df["Bậc đa thức"], poly_df["Lasso Test RMSE"], "d-", color="#16a34a", linewidth=2.2, label="Lasso Test RMSE (α=0.03)")
    axes[0].set_xticks([1, 2, 3, 4])
    axes[0].set_title("RMSE theo Bậc đa thức (Đa biến): OLS vs. Ridge/Lasso", fontsize=9.8, fontweight="bold")
    axes[0].set_xlabel("Bậc đa thức (Degree)")
    axes[0].set_ylabel("RMSE (Tỷ VNĐ)")
    axes[0].legend(fontsize=8)

    axes[1].scatter(x_1d[sub_tr], y_1d[sub_tr], color="#1d4ed8", s=36, label="Train (mẫu con)")
    axes[1].scatter(x_1d[sub_te], y_1d[sub_te], color="#f59e0b", marker="D", s=30, label="Test")
    axes[1].plot(demo2d["x_grid"], demo2d["curves"][1]["y_grid_ols"], color="#16a34a", linewidth=2.2, label="Bậc 1 (Tuyến tính)")
    axes[1].plot(demo2d["x_grid"], demo2d["curves"][10]["y_grid_ols"], color="#dc2626", linestyle=":", linewidth=2.2, label="Bậc 10 OLS (Overfit)")
    axes[1].plot(demo2d["x_grid"], demo2d["curves"][10]["y_grid_ridge"], color="#7c3aed", linewidth=2.2, label="Bậc 10 + Ridge")
    axes[1].set_ylim(0.5, 11.5)
    axes[1].set_title("Minh họa 2D Overfitting bậc 10 và tác dụng Ridge", fontsize=9.8, fontweight="bold")
    axes[1].set_xlabel("Diện tích (m²)")
    axes[1].set_ylabel("Giá bán (Tỷ VNĐ)")
    axes[1].legend(fontsize=7.6)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_8_poly_overfitting.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.9: Quét alpha Ridge vs Lasso & Sparsity
    sweep_df = sweep_regularization_alpha(X_num[prep.train_indices], prep.y_train, X_num[prep.test_indices], prep.y_test, degree=3)
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.2), dpi=300)
    axes[0].semilogx(sweep_df["alpha"], sweep_df["Ridge Test RMSE"], "o-", color="#2563eb", linewidth=2.0, label="Ridge (L2) Test RMSE")
    axes[0].semilogx(sweep_df["alpha"], sweep_df["Lasso Test RMSE"], "s-", color="#16a34a", linewidth=2.0, label="Lasso (L1) Test RMSE")
    axes[0].set_title("Ảnh hưởng hệ số phạt α lên Test RMSE (Đa thức bậc 3)", fontsize=9.8, fontweight="bold")
    axes[0].set_xlabel("Hệ số phạt α (thang log)")
    axes[0].set_ylabel("Test RMSE (Tỷ VNĐ)")
    axes[0].legend(fontsize=8.5)

    axes[1].semilogx(sweep_df["alpha"], sweep_df["Lasso Số trọng số != 0"], "o-", color="#ea580c", linewidth=2.2, label="Số đặc trưng có w ≠ 0")
    axes[1].axhline(int(sweep_df["Tổng số đặc trưng"].iloc[0]), linestyle="--", color="#475569",
                    label=f"Tổng đặc trưng = {int(sweep_df['Tổng số đặc trưng'].iloc[0])}")
    axes[1].set_title("Khả năng chọn lọc đặc trưng (Sparsity) của Lasso (L1)", fontsize=9.8, fontweight="bold")
    axes[1].set_xlabel("Hệ số phạt α (thang log)")
    axes[1].set_ylabel("Số đặc trưng giữ lại")
    axes[1].legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_9_ridge_lasso_alpha.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.10: Benchmark đa kích thước C (ctypes) vs NumPy vs scikit-learn
    bench_sizes = [500, 2000, 5000, 10000, 25000]
    bench_rows = []
    for n_sz in bench_sizes:
        b = run_c_vs_numpy_benchmark(n_samples=n_sz, n_features=20, n_iters=1000, learning_rate=0.05, n_repeats=3, seed=42)
        bench_rows.append(b)
    bench_df = pd.DataFrame(bench_rows)

    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3), dpi=300)
    x_pos = np.arange(len(bench_sizes))
    w_bar = 0.28
    axes[0].bar(x_pos - w_bar, bench_df["c_time_ms"], width=w_bar, label="C Core (ctypes)", color="#16a34a")
    axes[0].bar(x_pos, bench_df["numpy_time_ms"], width=w_bar, label="NumPy GD", color="#2563eb")
    axes[0].bar(x_pos + w_bar, bench_df["sklearn_time_ms"], width=w_bar, label="scikit-learn (SVD)", color="#7c3aed")
    axes[0].set_xticks(x_pos)
    axes[0].set_xticklabels([f"{n:,}" for n in bench_sizes])
    axes[0].set_title("Thời gian huấn luyện theo số mẫu N (d = 20, 1.000 vòng)", fontsize=9.6, fontweight="bold")
    axes[0].set_xlabel("Số mẫu huấn luyện (N)")
    axes[0].set_ylabel("Thời gian trung vị (ms)")
    axes[0].legend(fontsize=8.2)

    axes[1].plot([f"{n:,}" for n in bench_sizes], bench_df["speedup_c_vs_numpy"], "o-", color="#0d9488", linewidth=2.4, markersize=8)
    axes[1].axhline(1.0, linestyle="--", color="#dc2626", linewidth=1.2, label="Mốc hòa tốc độ (1.0×)")
    for i, sp in enumerate(bench_df["speedup_c_vs_numpy"]):
        axes[1].text(i, sp + 0.08, f"{sp:.2f}×", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0f766e")
    axes[1].set_title("Hệ số tăng tốc Speedup của lõi C (ctypes) so với NumPy", fontsize=9.6, fontweight="bold")
    axes[1].set_xlabel("Số mẫu huấn luyện (N)")
    axes[1].set_ylabel("Speedup = T_NumPy / T_C (lần)")
    axes[1].set_ylim(0, max(bench_df["speedup_c_vs_numpy"]) * 1.25)
    axes[1].legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_10_c_vs_numpy_benchmark.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Hình 4.11: Kịch bản demo dự đoán 4 căn nhà tại Trà Vinh & biểu đồ giải thích căn nhà mẫu 1
    demo_houses = [
        {
            "mo_ta": "Nhà phố mặt tiền Phường 1 (TP. Trà Vinh)",
            "dien_tich": 120.0, "so_phong_ngu": 4, "so_phong_wc": 3, "so_tang": 3,
            "mat_tien_m": 6.0, "khoang_cach_trung_tam_km": 0.7, "nam_xay_dung": 2023,
            "vi_tri": "Phường 1 (TP. Trà Vinh)", "loai_duong": "Mặt tiền đường lớn", "phap_ly": "Sổ hồng riêng",
        },
        {
            "mo_ta": "Nhà 2 tầng đường nội bộ Phường 5 (TP. Trà Vinh)",
            "dien_tich": 100.0, "so_phong_ngu": 3, "so_phong_wc": 2, "so_tang": 2,
            "mat_tien_m": 5.0, "khoang_cach_trung_tam_km": 2.0, "nam_xay_dung": 2020,
            "vi_tri": "Phường 5 (TP. Trà Vinh)", "loai_duong": "Đường nhựa nội bộ", "phap_ly": "Sổ hồng riêng",
        },
        {
            "mo_ta": "Nhà cấp 4 hẻm xe hơi Xã Long Đức (TP. Trà Vinh)",
            "dien_tich": 150.0, "so_phong_ngu": 3, "so_phong_wc": 2, "so_tang": 1,
            "mat_tien_m": 6.5, "khoang_cach_trung_tam_km": 5.2, "nam_xay_dung": 2018,
            "vi_tri": "Xã Long Đức (TP. Trà Vinh)", "loai_duong": "Hẻm xe hơi", "phap_ly": "Sổ đỏ thổ cư",
        },
        {
            "mo_ta": "Nhà vườn hẻm xe máy Huyện Càng Long",
            "dien_tich": 180.0, "so_phong_ngu": 2, "so_phong_wc": 1, "so_tang": 1,
            "mat_tien_m": 7.0, "khoang_cach_trung_tam_km": 14.5, "nam_xay_dung": 2014,
            "vi_tri": "Huyện Càng Long", "loai_duong": "Hẻm xe máy", "phap_ly": "Giấy tờ hợp lệ",
        },
    ]

    demo_results = []
    first_contrib_df = None
    for idx, h in enumerate(demo_houses):
        row_df = pd.DataFrame([{k: v for k, v in h.items() if k != "mo_ta"}])
        X_u = prep.transform_dataframe(row_df)
        p_np, cdf = explain_single_prediction(X_u[0], np_gd.weights_, np_gd.bias_, prep.feature_names, top_k=10)
        p_c = float(c_gd.predict(X_u)[0])
        p_sk = float(sk_lr.predict(X_u)[0])
        if idx == 0:
            first_contrib_df = cdf
        demo_results.append({
            "mo_ta": h["mo_ta"],
            "dien_tich": h["dien_tich"],
            "vi_tri": h["vi_tri"],
            "loai_duong": h["loai_duong"],
            "pred_np": round(p_np, 2),
            "pred_c": round(p_c, 2),
            "pred_sk": round(p_sk, 2),
            "don_gia_tr_m2": round(p_np * 1000.0 / h["dien_tich"], 1),
        })

    # Vẽ Hình 4.11 từ căn nhà mẫu 1
    cdf_plot = first_contrib_df.iloc[::-1]
    bar_cols = ["#16a34a" if v >= 0 else "#dc2626" for v in cdf_plot["Đóng góp (Tỷ VNĐ)"]]
    fig, ax = plt.subplots(figsize=(9.2, 4.4), dpi=300)
    ax.barh(cdf_plot["Yếu tố"], cdf_plot["Đóng góp (Tỷ VNĐ)"], color=bar_cols, edgecolor="#1e293b", linewidth=0.5)
    ax.axvline(0, color="#0f172a", linewidth=1.0)
    ax.set_title(
        f"Phân rã đóng góp các yếu tố – Nhà phố 120 m², Phường 1 (Dự đoán: {demo_results[0]['pred_np']:.2f} tỷ, Intercept: {np_gd.bias_:.2f} tỷ)",
        fontsize=9.8, fontweight="bold"
    )
    ax.set_xlabel("Mức đóng góp vào giá dự đoán (Tỷ VNĐ)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_4_11_demo_explanation.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Xuất toàn bộ số liệu thực nghiệm chính xác ra JSON để báo cáo Word đọc dùng trực tiếp
    stats = {
        "eda": {
            "n_rows_raw": eda.n_rows,
            "n_cols": eda.n_cols,
            "total_missing": eda.total_missing,
            "missing_counts": {k: v for k, v in eda.missing_counts.items() if v > 0},
            "total_outlier_rows": eda.total_outlier_rows,
            "n_rows_clean": len(clean_df),
            "n_train": len(prep.X_train),
            "n_test": len(prep.X_test),
            "n_features_encoded": len(prep.feature_names),
            "price_min": round(float(clean_df["gia_ty_vnd"].min()), 2),
            "price_max": round(float(clean_df["gia_ty_vnd"].max()), 2),
            "price_mean": round(float(clean_df["gia_ty_vnd"].mean()), 2),
            "price_median": round(float(clean_df["gia_ty_vnd"].median()), 2),
            "price_std": round(float(clean_df["gia_ty_vnd"].std()), 2),
            "corr_with_price": {
                k: round(float(corr_mat.loc[k, "gia_ty_vnd"]), 3) for k in prep.numeric_cols
            },
        },
        "models_linear": {
            "numpy_gd": {
                "train": m_tr_np, "test": m_te_np, "time_ms": round(np_gd.train_time_ * 1000, 3),
                "init_loss": round(np_gd.loss_history_[0], 4), "final_loss": round(np_gd.loss_history_[-1], 4),
                "max_w_diff_vs_sk": float(np.max(np.abs(np_gd.weights_ - sk_lr.coef_))),
            },
            "c_gd": {
                "train": m_tr_c, "test": m_te_c, "time_ms": round(c_gd.train_time_ * 1000, 3),
                "max_w_diff_vs_np": float(np.max(np.abs(c_gd.weights_ - np_gd.weights_))),
                "max_w_diff_vs_sk": float(np.max(np.abs(c_gd.weights_ - sk_lr.coef_))),
            },
            "sklearn_lr": {
                "train": m_tr_sk, "test": m_te_sk, "time_ms": round(sk_time * 1000, 3),
            },
            "ridge_default": {"test": m_te_ridge},
            "lasso_default": {"test": m_te_lasso},
        },
        "learning_rates": [
            {
                "lr": lr_v,
                "completed_iters": info["completed_iters"],
                "final_loss": None if not np.isfinite(info["final_loss"]) else round(float(info["final_loss"]), 4),
                "test_rmse": None if not np.isfinite(info["test_rmse"]) else round(float(info["test_rmse"]), 4),
                "status": info["status"],
            }
            for lr_v, info in lr_res.items()
        ],
        "scaling": scaling_summary,
        "polynomial": poly_df.round(4).to_dict(orient="records"),
        "benchmark": bench_df.round(4).to_dict(orient="records"),
        "demo_houses": demo_results,
        "top_weights": imp_df.head(10).round(4).to_dict(orient="records"),
        "desc_stats": clean_df[prep.numeric_cols + ["gia_ty_vnd"]].describe().round(2).to_dict(),
    }

    (FIG_DIR / "experiment_stats.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Đã xuất thành công {len(list(FIG_DIR.glob('*.png')))} hình ảnh 300 DPI và experiment_stats.json vào {FIG_DIR}")


if __name__ == "__main__":
    main()
