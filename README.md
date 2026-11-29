# Đề tài 8: Hồi Quy Tuyến Tính Dự Đoán Giá Nhà Đất

Repository thực hiện **Thực tập Đồ án Chuyên ngành** – Khoa Công nghệ thông tin, Trường Kỹ thuật và Công nghệ, Trường Đại học Trà Vinh.

---

## 1. Thông tin tác giả & liên lạc
*(Điền thông tin cá nhân của bạn vào các khung `[...]` trước khi nộp)*

* **Tên đề tài:** Hồi quy tuyến tính dự đoán giá nhà đất
* **Sinh viên thực hiện:** `[Họ và tên sinh viên]`
* **MSSV:** `[Mã số sinh viên]`
* **Lớp:** `[Mã lớp]`
* **Giảng viên hướng dẫn:** ThS. Nguyễn Nhứt Lam
* **Email liên hệ:** `[email@st.tvu.edu.vn]`
* **Số điện thoại:** `[0xxx.xxx.xxx]`
* **GitHub Repository:** https://github.com/nguyenngocttu/csn-DX23TT80161-nguyenngoctu-dudoangianhadat.git

> * Hướng dẫn cài đặt chi tiết trên máy khác: **[setup/HUONG_DAN_CAI_DAT.md](setup/HUONG_DAN_CAI_DAT.md)**
> * Từ điển thuật ngữ & thư viện sử dụng: **[scr/TU_DIEN_THUAT_NGU_VA_THU_VIEN.md](scr/TU_DIEN_THUAT_NGU_VA_THU_VIEN.md)**

---

## 2. Tổ chức cây thư mục Repository (theo Quy định Khoa CNTT – TVU)

```text
├── README.md                                  # Mô tả tổng quan, chi tiết file & thông tin liên lạc
├── .gitignore                                 # Loại trừ .venv/, __pycache__/, file tạm khi push GitHub
├── setup/                                     # Cài đặt, cấu hình và dữ liệu thử báo cáo Hội đồng
│   ├── requirements.txt                       # Danh sách thư viện Python cần cài
│   ├── install_and_run.ps1                    # Script cài đặt & khởi chạy tự động (Windows)
│   ├── HUONG_DAN_CAI_DAT.md                   # Hướng dẫn cài đặt và xử lý lỗi khi chạy trên máy khác
│   └── nha_dat_tra_vinh.csv                   # Bản sao tập dữ liệu thử tương ứng kết quả trong Đồ án
├── scr/                                       # Mã nguồn chương trình (source code) & dữ liệu thử nghiệm
│   ├── app.py                                 # Ứng dụng giao diện web Streamlit (6 tab tương tác)
│   ├── requirements.txt                       # Bản sao danh sách thư viện cho chạy độc lập trong scr/
│   ├── TU_DIEN_THUAT_NGU_VA_THU_VIEN.md       # Từ điển giải thích toàn bộ thuật ngữ ML, C và thư viện
│   ├── data/
│   │   ├── generate_dataset.py                # Script sinh dữ liệu nhà đất Trà Vinh (500 mẫu, 11 cột)
│   │   └── nha_dat_tra_vinh.csv               # Bộ dữ liệu nhà đất Trà Vinh (có thiếu & ngoại lai mẫu)
│   ├── src/
│   │   ├── __init__.py                        # Khởi tạo Python package
│   │   ├── preprocessing.py                   # EDA, điền thiếu median/mode, lọc IQR, One-Hot, Scaler
│   │   ├── custom_gd.py                       # Tự cài đặt Batch Gradient Descent bằng NumPy
│   │   ├── models.py                          # sklearn LinearRegression, Polynomial, Ridge, Lasso
│   │   ├── evaluation.py                      # MAE, RMSE, R², MAPE & giải thích đóng góp tuyến tính
│   │   └── c_core/
│   │       ├── __init__.py                    # Khởi tạo sub-package lõi C
│   │       ├── gd_core.c                      # Lõi thuật toán Gradient Descent viết bằng C thuần
│   │       ├── build_c.py                     # Script tự động biên dịch gd_core.c → .dll / .so
│   │       ├── c_gd_wrapper.py                # Wrapper Python gọi lõi C qua ctypes & Benchmark
│   │       └── gd_core.dll                    # Thư viện động x64 biên dịch sẵn cho Windows
│   └── notebooks/
│       └── phan_tich_du_doan_gia_nha.ipynb    # Jupyter Notebook tổng hợp quy trình thực nghiệm
├── progress-report/                           # [Bắt buộc] Báo cáo tiến độ hàng tuần
│   └── README.md
├── thesis/                                    # [Bắt buộc] Tài liệu văn bản của Đồ án
│   ├── doc/                                   # Quyển báo cáo Đồ án dạng Word (.docx)
│   ├── pdf/                                   # Bản xuất PDF của quyển Đồ án (.pdf)
│   ├── html/                                  # Tài liệu dạng web (nếu có)
│   ├── abs/                                   # Slide báo cáo (.pptx), tóm tắt, video demo
│   └── refs/                                  # Tài liệu tham khảo (theo định dạng IEEE)
├── soft/                                      # Phần mềm & công cụ liên quan
│   └── README.md
└── docker/                                    # Triển khai ứng dụng bằng Docker
    ├── Dockerfile
    └── docker-compose.yml
```

---

## 3. Luồng xử lý & Kiến trúc hệ thống

```text
scr/data/nha_dat_tra_vinh.csv (hoặc CSV người dùng tải lên)
        │
        ▼
scr/src/preprocessing.py  ──► EDA → Điền thiếu → Lọc IQR → One-Hot → Train/Test → Chuẩn hóa
        │
        ├──► scr/src/custom_gd.py           (NumPy Gradient Descent tự cài đặt)
        ├──► scr/src/c_core/c_gd_wrapper.py (Lõi C gd_core.dll gọi qua ctypes)
        └──► scr/src/models.py              (sklearn LinearRegression, Polynomial, Ridge, Lasso)
                      │
                      ▼
        scr/src/evaluation.py (MAE, RMSE, R², MAPE, Contribution Breakdown)
                      │
                      ▼
        scr/app.py (Giao diện Streamlit 6 tab tương tác)
```

---

## 4. Đối chiếu yêu cầu Đề tài 8 với mã nguồn

| Yêu cầu Đề tài 8 | File xử lý chính | Vị trí hiển thị |
| :--- | :--- | :--- |
| Khám phá dữ liệu (EDA) & Tiền xử lý | `scr/src/preprocessing.py` | Tab 1 |
| Tự cài đặt Linear Regression bằng Gradient Descent (NumPy), vẽ hàm mất mát | `scr/src/custom_gd.py` | Tab 2 |
| Thử nghiệm Learning Rate và chuẩn hóa dữ liệu | `scr/src/custom_gd.py`, `scr/src/preprocessing.py` | Tab 2 |
| So sánh với `LinearRegression` của `scikit-learn` | `scr/src/models.py`, `scr/src/evaluation.py` | Tab 2 & Tab 3 |
| Đánh giá MAE, RMSE, $R^2$; biểu đồ giá thực tế vs. dự đoán | `scr/src/evaluation.py`, `scr/app.py` | Tab 3 |
| Demo nhập thông tin nhà, nhận giá dự đoán | `scr/app.py`, `scr/src/preprocessing.py` | Tab 4 |
| *Mở rộng:* Dữ liệu nhà đất Trà Vinh | `scr/data/generate_dataset.py`, `scr/data/nha_dat_tra_vinh.csv` | Toàn bộ 6 tab |
| *Mở rộng:* Hồi quy đa thức, Overfitting, Ridge/Lasso | `scr/src/models.py` | Tab 5 |
| *Mở rộng:* Lõi thuật toán bằng C, gọi qua `ctypes`, so sánh tốc độ với NumPy | `scr/src/c_core/gd_core.c`, `c_gd_wrapper.py`, `build_c.py` | Tab 2 & Tab 6 |

---

## 5. Khởi chạy nhanh

### Cách 1: Chạy trực tiếp trên Windows (PowerShell)
```powershell
# Cài đặt và chạy tự động bằng script có sẵn:
.\setup\install_and_run.ps1
```
Hoặc chạy thủ công từng lệnh:
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r setup\requirements.txt
.\.venv\Scripts\streamlit.exe run scr\app.py
```

### Cách 2: Chạy bằng Docker
```bash
cd docker
docker compose up --build
```
Sau đó mở trình duyệt tại `http://localhost:8501`.
