"""
Tạo bộ dữ liệu nhà đất Trà Vinh phục vụ đề tài Hồi quy tuyến tính dự đoán giá nhà đất.

Bộ dữ liệu phản ánh mặt bằng giá nhà đất tham khảo tại TP. Trà Vinh và các khu vực
lân cận (Phường 1..9, Xã Long Đức, Huyện Châu Thành, Huyện Càng Long, TX. Duyên Hải),
có bổ sung một tỷ lệ nhỏ giá trị thiếu (~2.5%) và ngoại lai (~2%) để minh họa đầy đủ
quy trình khám phá dữ liệu (EDA) và tiền xử lý dữ liệu.
"""

from pathlib import Path
import numpy as np
import pandas as pd


# Bảng khu vực tại Trà Vinh kèm hệ số giá đất tham khảo (triệu VNĐ / m2 cơ sở) và khoảng cách trung tâm (km)
VI_TRI_CONFIG = {
    "Phường 1 (TP. Trà Vinh)": {"don_gia_dat": 24.0, "kc_mean": 0.8, "kc_std": 0.4, "weight": 0.11},
    "Phường 2 (TP. Trà Vinh)": {"don_gia_dat": 21.5, "kc_mean": 1.1, "kc_std": 0.4, "weight": 0.10},
    "Phường 3 (TP. Trà Vinh)": {"don_gia_dat": 22.5, "kc_mean": 1.0, "kc_std": 0.4, "weight": 0.10},
    "Phường 4 (TP. Trà Vinh)": {"don_gia_dat": 19.5, "kc_mean": 1.6, "kc_std": 0.5, "weight": 0.09},
    "Phường 5 (TP. Trà Vinh)": {"don_gia_dat": 18.5, "kc_mean": 2.0, "kc_std": 0.6, "weight": 0.09},
    "Phường 6 (TP. Trà Vinh)": {"don_gia_dat": 17.5, "kc_mean": 2.3, "kc_std": 0.6, "weight": 0.08},
    "Phường 7 (TP. Trà Vinh)": {"don_gia_dat": 16.5, "kc_mean": 2.8, "kc_std": 0.7, "weight": 0.09},
    "Phường 8 (TP. Trà Vinh)": {"don_gia_dat": 15.0, "kc_mean": 3.5, "kc_std": 0.8, "weight": 0.07},
    "Phường 9 (TP. Trà Vinh)": {"don_gia_dat": 14.0, "kc_mean": 4.2, "kc_std": 1.0, "weight": 0.07},
    "Xã Long Đức (TP. Trà Vinh)": {"don_gia_dat": 11.5, "kc_mean": 5.5, "kc_std": 1.4, "weight": 0.08},
    "Huyện Châu Thành": {"don_gia_dat": 9.5, "kc_mean": 8.5, "kc_std": 2.2, "weight": 0.06},
    "Huyện Càng Long": {"don_gia_dat": 8.0, "kc_mean": 15.0, "kc_std": 3.5, "weight": 0.06},
}

LOAI_DUONG_BONUS_TY = {
    "Mặt tiền đường lớn": 1.15,
    "Đường nhựa nội bộ": 0.55,
    "Hẻm xe hơi": 0.25,
    "Hẻm xe máy": -0.15,
}

LOAI_DUONG_WEIGHTS = [0.22, 0.30, 0.28, 0.20]

PHAP_LY_BONUS_TY = {
    "Sổ hồng riêng": 0.25,
    "Sổ đỏ thổ cư": 0.12,
    "Giấy tờ hợp lệ": -0.18,
}

PHAP_LY_WEIGHTS = [0.62, 0.26, 0.12]


def generate_tra_vinh_housing_data(
    n_samples: int = 500,
    seed: int = 42,
    include_raw_issues: bool = True,
) -> pd.DataFrame:
    """Sinh bộ dữ liệu nhà đất Trà Vinh có cấu trúc tuyến tính thực tế kèm nhiễu nhẹ."""
    rng = np.random.default_rng(seed)

    vi_tri_list = list(VI_TRI_CONFIG.keys())
    vi_tri_probs = np.array([VI_TRI_CONFIG[k]["weight"] for k in vi_tri_list], dtype=float)
    vi_tri_probs /= vi_tri_probs.sum()

    vi_tri = rng.choice(vi_tri_list, size=n_samples, p=vi_tri_probs)
    loai_duong = rng.choice(
        list(LOAI_DUONG_BONUS_TY.keys()), size=n_samples, p=LOAI_DUONG_WEIGHTS
    )
    phap_ly = rng.choice(
        list(PHAP_LY_BONUS_TY.keys()), size=n_samples, p=PHAP_LY_WEIGHTS
    )

    # Diện tích đất/nhà (m2) - phân bố lệch phải nhẹ giống thực tế nhà phố Trà Vinh
    dien_tich = np.round(rng.gamma(shape=5.2, scale=19.5, size=n_samples) + 32.0, 1)
    dien_tich = np.clip(dien_tich, 45.0, 320.0)

    # Số tầng phụ thuộc nhẹ vào diện tích và khu vực trung tâm
    is_center = np.isin(
        vi_tri,
        [
            "Phường 1 (TP. Trà Vinh)",
            "Phường 2 (TP. Trà Vinh)",
            "Phường 3 (TP. Trà Vinh)",
            "Phường 4 (TP. Trà Vinh)",
            "Phường 5 (TP. Trà Vinh)",
        ],
    )
    so_tang = np.where(
        is_center,
        rng.choice([1, 2, 3, 4], size=n_samples, p=[0.28, 0.42, 0.22, 0.08]),
        rng.choice([1, 2, 3], size=n_samples, p=[0.55, 0.35, 0.10]),
    )

    # Số phòng ngủ tương quan dương với diện tích và số tầng
    base_rooms = np.round(0.014 * dien_tich + 0.75 * so_tang + rng.normal(0.3, 0.6, n_samples))
    so_phong_ngu = np.clip(base_rooms, 1, 6).astype(int)

    # Số phòng vệ sinh
    so_phong_wc = np.clip(
        so_phong_ngu - rng.choice([0, 1], size=n_samples, p=[0.55, 0.45]), 1, 5
    ).astype(int)

    # Mặt tiền (m)
    mat_tien_m = np.round(
        np.clip(3.8 + 0.018 * dien_tich + rng.normal(0.0, 0.9, n_samples), 4.0, 12.0), 1
    )

    # Khoảng cách tới trung tâm TP. Trà Vinh (km)
    khoang_cach = np.array(
        [
            max(
                0.2,
                rng.normal(VI_TRI_CONFIG[vt]["kc_mean"], VI_TRI_CONFIG[vt]["kc_std"]),
            )
            for vt in vi_tri
        ]
    )
    khoang_cach = np.round(khoang_cach, 2)

    # Năm xây dựng (2005 - 2026)
    nam_xay_dung = rng.integers(2005, 2027, size=n_samples)
    tuoi_nha = 2026 - nam_xay_dung

    # Tính giá bán thực tế (Tỷ VNĐ) dựa trên mô hình kinh tế nhà đất Trà Vinh
    don_gia_khu_vuc = np.array([VI_TRI_CONFIG[vt]["don_gia_dat"] for vt in vi_tri])
    duong_bonus = np.array([LOAI_DUONG_BONUS_TY[ld] for ld in loai_duong])
    phap_ly_bonus = np.array([PHAP_LY_BONUS_TY[pl] for pl in phap_ly])

    # Giá thành phần:
    # - Giá trị đất theo diện tích & khu vực (triệu/m2 -> tỷ)
    # - Giá trị xây dựng theo số tầng, số phòng ngủ, phòng WC
    # - Cộng/trừ theo mặt tiền, loại đường, pháp lý, khoảng cách trung tâm, tuổi nhà
    gia_ty = (
        0.0155 * dien_tich * (don_gia_khu_vuc / 16.0)
        + 0.075 * (don_gia_khu_vuc - 14.0)
        + 0.38 * so_tang
        + 0.22 * so_phong_ngu
        + 0.14 * so_phong_wc
        + 0.095 * mat_tien_m
        + duong_bonus
        + phap_ly_bonus
        - 0.045 * khoang_cach
        - 0.028 * tuoi_nha
        + 0.35
    )

    # Thêm nhiễu thị trường thực tế (~0.26 tỷ VNĐ)
    noise = rng.normal(0.0, 0.26, size=n_samples)
    gia_ty = np.round(np.clip(gia_ty + noise, 0.55, 16.0), 2)

    df = pd.DataFrame(
        {
            "dien_tich": dien_tich,
            "so_phong_ngu": so_phong_ngu.astype(float),
            "so_phong_wc": so_phong_wc.astype(float),
            "so_tang": so_tang.astype(float),
            "mat_tien_m": mat_tien_m,
            "khoang_cach_trung_tam_km": khoang_cach,
            "nam_xay_dung": nam_xay_dung.astype(float),
            "vi_tri": vi_tri,
            "loai_duong": loai_duong,
            "phap_ly": phap_ly,
            "gia_ty_vnd": gia_ty,
        }
    )

    if include_raw_issues:
        # Chèn một tỷ lệ nhỏ giá trị thiếu (~2.5%) để minh họa bước làm sạch dữ liệu
        for col, rate in [
            ("mat_tien_m", 0.024),
            ("so_phong_wc", 0.018),
            ("nam_xay_dung", 0.020),
            ("phap_ly", 0.014),
        ]:
            missing_idx = rng.choice(n_samples, size=max(1, int(n_samples * rate)), replace=False)
            df.loc[missing_idx, col] = np.nan

        # Chèn ~8 điểm ngoại lai (nhập nhầm số liệu hoặc biệt thự siêu sang đột biến)
        outlier_idx = rng.choice(n_samples, size=8, replace=False)
        df.loc[outlier_idx[:4], "gia_ty_vnd"] = np.round(
            df.loc[outlier_idx[:4], "gia_ty_vnd"] * rng.uniform(2.3, 2.9, size=4), 2
        )
        df.loc[outlier_idx[4:], "dien_tich"] = np.round(rng.uniform(460, 620, size=4), 1)

    return df


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    out_path = out_dir / "nha_dat_tra_vinh.csv"
    df = generate_tra_vinh_housing_data(n_samples=500, seed=42, include_raw_issues=True)
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"Đã tạo bộ dữ liệu nhà đất Trà Vinh tại: {out_path} ({len(df)} dòng, {df.shape[1]} cột)")


if __name__ == "__main__":
    main()
