# Hướng Dẫn Cài Đặt và Chạy Ứng Dụng Trên Máy Khác

Tài liệu này hướng dẫn chi tiết cách mang ứng dụng **Đề tài 8: Hồi quy tuyến tính dự đoán giá nhà đất** sang một máy tính khác để cài đặt, chạy demo Streamlit và chạy Notebook báo cáo.

---

## 1. Những gì cần chép sang máy khác

Khi chép dự án sang máy khác (bằng USB, Google Drive, OneDrive hoặc Git), hãy giữ lại các tệp/thư mục sau:

| Thành phần | Cần chép? | Ghi chú |
| :--- | :---: | :--- |
| `README.md`, `.gitignore` | **Có** | Tài liệu gốc repository và cấu hình Git |
| `setup/` | **Có** | Gồm `requirements.txt`, `install_and_run.ps1`, `HUONG_DAN_CAI_DAT.md`, `nha_dat_tra_vinh.csv` |
| `scr/` | **Có** | Toàn bộ mã nguồn (`app.py`, `src/`, `data/`, `notebooks/`, `src/c_core/gd_core.dll`) |
| `progress-report/` | **Có** | Báo cáo tiến độ hàng tuần |
| `thesis/` | **Có** | Quyển báo cáo Word (`doc/`), PDF (`pdf/`), Slide (`abs/`), Tài liệu tham khảo (`refs/`) |
| `soft/`, `docker/` | **Có** | Thông tin phần mềm và cấu hình Docker |
| `.venv/` | **KHÔNG** | Môi trường ảo phụ thuộc đường dẫn từng máy — **xóa hoặc bỏ qua**, tạo mới ở máy đích |
| `__pycache__/` | **KHÔNG** | File cache Python tự sinh lại khi chạy |

---

## 2. Yêu cầu phần mềm trên máy đích

### Bắt buộc
1. **Python 3.10 – 3.12 (khuyến nghị Python 3.12 bản 64-bit):**
   * Tải tại: https://www.python.org/downloads/
   * **Lưu ý trên Windows:** Khi cài đặt, **bắt buộc tích chọn** ô **`Add python.exe to PATH`** ở màn hình đầu tiên.
   * Hoặc cài nhanh bằng PowerShell (Windows 10/11):
     ```powershell
     winget install -e --id Python.Python.3.12
     ```
2. **Kết nối Internet** (chỉ cần lần đầu để tải thư viện trong `requirements.txt` qua `pip`; sau khi cài xong có thể demo hoàn toàn offline).

### Tùy chọn (về lõi thuật toán C / `ctypes`)
* **Trên máy Windows 64-bit:** File `src/c_core/gd_core.dll` đi kèm đã được biên dịch sẵn với liên kết tĩnh (`/MT`), nên **máy Windows 64-bit khác KHÔNG cần cài Visual Studio hay GCC** vẫn chạy được Tab 6 (`Lõi C & Benchmark`) ngay lập tức.
* **Chỉ cần cài trình biên dịch C** (Visual Studio Build Tools, MinGW-w64 `gcc`, `clang` hoặc `zig`) trong 2 trường hợp:
  1. Bạn chạy trên **macOS hoặc Linux** (cần biên dịch ra `.dylib` hoặc `.so`).
  2. Bạn chỉnh sửa mã nguồn `src/c_core/gd_core.c` và muốn biên dịch lại.

---

## 3. Hướng dẫn cài đặt và chạy trên Windows (PowerShell)

### Bước 1: Mở PowerShell tại thư mục dự án
Nhấn giữ `Shift` + chuột phải vào khoảng trống trong thư mục dự án → chọn **Open PowerShell window here** (hoặc **Open in Terminal**).

Kiểm tra Python đã nhận chưa:
```powershell
python --version
```
*(Kết quả mong đợi ví dụ: `Python 3.12.10`. Nếu máy chỉ nhận lệnh `py`, thay `python` bằng `py` ở các bước tạo `.venv` bên dưới.)*

### Bước 2: Tạo môi trường ảo `.venv`
```powershell
python -m venv .venv
```

### Bước 3: Kích hoạt môi trường ảo
```powershell
.\.venv\Scripts\Activate.ps1
```
> **Nếu gặp lỗi màu đỏ liên quan đến ExecutionPolicy**, chạy 1 trong 2 cách sau:
> * Cách 1: Cho phép chạy script cho tài khoản hiện tại rồi kích hoạt lại:
>   ```powershell
>   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
>   .\.venv\Scripts\Activate.ps1
>   ```
> * Cách 2: Không cần kích hoạt, gọi trực tiếp `.\.venv\Scripts\pip.exe` và `.\.venv\Scripts\streamlit.exe` ở các bước dưới.

### Bước 4: Cài đặt các thư viện cần thiết
```powershell
pip install -r setup/requirements.txt
```
*(Nếu không kích hoạt `.venv`, chạy: `.\.venv\Scripts\pip.exe install -r setup\requirements.txt`)*

### Bước 5: (Tùy chọn) Tạo lại dữ liệu hoặc biên dịch lại lõi C
Chỉ cần chạy nếu bạn chưa có file `scr/data/nha_dat_tra_vinh.csv` hoặc muốn biên dịch lại `gd_core.dll`:
```powershell
python scr/data/generate_dataset.py
python scr/src/c_core/build_c.py
```

### Bước 6: Khởi chạy ứng dụng Streamlit
```powershell
streamlit run scr/app.py
```
*(Hoặc chạy thẳng không cần kích hoạt `.venv`: `.\.venv\Scripts\streamlit.exe run scr\app.py` — hoặc dùng script tự động `.\setup\install_and_run.ps1`)*

Trình duyệt sẽ tự mở địa chỉ **`http://localhost:8501`**. Để dừng ứng dụng, nhấn **`Ctrl + C`** trong cửa sổ PowerShell.

---

## 4. Hướng dẫn cài đặt và chạy trên macOS / Linux

```bash
# 1. Di chuyển vào thư mục dự án
cd duong-dan-toi-du-an

# 2. Tạo và kích hoạt môi trường ảo
python3 -m venv .venv
source .venv/bin/activate

# 3. Cài đặt thư viện
pip install -r requirements.txt

# 4. Biên dịch lõi C sang thư viện động (.so trên Linux / .dylib trên macOS)
python src/c_core/build_c.py

# 5. Chạy ứng dụng Streamlit
streamlit run app.py
```

---

## 5. Chạy Notebook báo cáo (`notebooks/phan_tich_du_doan_gia_nha.ipynb`)

* **Cách 1 (Khuyên dùng – VS Code):** Mở thư mục dự án trong VS Code → mở file `notebooks/phan_tich_du_doan_gia_nha.ipynb` → chọn Kernel là **`.venv (Python 3.12)`** → bấm **Run All**.
* **Cách 2 (Trình duyệt Jupyter):**
  ```powershell
  pip install jupyter
  jupyter notebook notebooks/phan_tich_du_doan_gia_nha.ipynb
  ```

---

## 6. Xử lý các lỗi thường gặp khi chạy ở máy khác

| Lỗi gặp phải | Nguyên nhân | Cách khắc phục |
| :--- | :--- | :--- |
| `python is not recognized` hoặc bị chuyển sang Microsoft Store | Chưa cài Python hoặc quên tích `Add python.exe to PATH` | Cài lại Python 3.12 64-bit và tích `Add python.exe to PATH`, sau đó mở lại PowerShell mới |
| `running scripts is disabled on this system` khi chạy `Activate.ps1` | Chính sách bảo mật mặc định của PowerShell | Chạy `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` hoặc chạy trực tiếp `.\.venv\Scripts\streamlit.exe run app.py` |
| Lỗi `OSError: [WinError 193] %1 is not a valid Win32 application` ở Tab 6 | Máy đích đang dùng Python **32-bit** trong khi `gd_core.dll` là **64-bit** | Gỡ Python 32-bit, cài Python **64-bit** rồi tạo lại `.venv` |
| Tab 6 báo `Chưa biên dịch lõi C` | Đang chạy trên macOS/Linux hoặc file `gd_core.dll` bị thiếu | Chạy `python src/c_core/build_c.py` (hoặc bấm nút **Biên dịch lõi C ngay** trên giao diện) |
| Lỗi `Port 8501 is already in use` | Đã có một phiên Streamlit khác đang chạy | Đóng terminal cũ hoặc đổi cổng: `streamlit run app.py --server.port 8502` |
