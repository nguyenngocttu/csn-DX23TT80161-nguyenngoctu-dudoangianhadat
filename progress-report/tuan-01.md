# Báo Cáo Tiến Độ Thực Tập Đồ Án Chuyên Ngành – Tuần 01

* **Đề tài:** Hồi quy tuyến tính dự đoán giá nhà đất (Đề tài số 8)
* **Sinh viên thực hiện:** `[Họ và tên sinh viên]` – MSSV: `[Mã số sinh viên]` – Lớp: `[Mã lớp]`
* **Giảng viên hướng dẫn:** ThS. Nguyễn Nhứt Lam

---

## 1. Công việc đã hoàn thành
1. **Tổ chức kho mã nguồn GitHub Repository** theo đúng chuẩn cây thư mục của Khoa CNTT – ĐH Trà Vinh (`setup/`, `scr/`, `progress-report/`, `thesis/{doc,pdf,html,abs,refs}/`, `soft/`, `docker/`, `README.md`).
2. **Xây dựng dữ liệu & Tiền xử lý (`scr/data/`, `scr/src/preprocessing.py`):**
   * Hoàn thiện bộ dữ liệu nhà đất Trà Vinh gồm 500 mẫu, 11 thuộc tính (12 khu vực hành chính tại TP. Trà Vinh, Châu Thành, Càng Long).
   * Cài đặt hoàn chỉnh quy trình EDA, điền khuyết median/mode, lọc ngoại lai 1,5×IQR, One-Hot Encoding và chuẩn hóa chống Data Leakage (`StandardScaler`, `MinMaxScaler`, `Raw`).
3. **Cài đặt lõi thuật toán & Mở rộng (`scr/src/`):**
   * Tự cài đặt Batch Gradient Descent bằng NumPy (`custom_gd.py`), vẽ hàm mất mát MSE, thử nghiệm Learning Rate & chuẩn hóa.
   * Cài đặt lõi thuật toán bằng ngôn ngữ C (`gd_core.c`), biên dịch thành `gd_core.dll` (MSVC `/O2 /MT`), tích hợp Python qua `ctypes` và chạy Benchmark tốc độ (nhanh hơn NumPy 2,32× trên dữ liệu Trà Vinh, sai lệch trọng số `1.39e-16`).
   * Đối chiếu `LinearRegression` của `scikit-learn` ($R^2 = 0.9519$ vs. $0.9532$) và hoàn thành mở rộng Hồi quy đa thức (Overfitting bậc 4) + Ridge (L2) / Lasso (L1).
4. **Giao diện ứng dụng Demo (`scr/app.py`):** Hoàn thiện ứng dụng web Streamlit gồm 6 tab tương tác, đã kiểm thử tự động (`AppTest`: 0 lỗi, 0 cảnh báo) và đóng gói `setup/install_and_run.ps1` + `docker/`.
5. **Quyển báo cáo Word (`thesis/doc/`):** Hoàn thiện bản thảo đầy đủ 5 chương (~45–50 trang nội dung chính), kèm 15 hình ảnh/sơ đồ 300 DPI, 20 bảng biểu, 14 tài liệu tham khảo chuẩn IEEE và Phụ lục.

## 2. Kế hoạch tiếp theo
* Điền thông tin cá nhân lên bìa quyển đồ án, kiểm tra và cập nhật Mục lục trong Microsoft Word, xuất bản PDF vào `thesis/pdf/`.
* Thiết kế slide thuyết trình `.pptx` lưu vào `thesis/abs/`.
* Trình giảng viên hướng dẫn góp ý và hoàn thiện trước khi bảo vệ.
