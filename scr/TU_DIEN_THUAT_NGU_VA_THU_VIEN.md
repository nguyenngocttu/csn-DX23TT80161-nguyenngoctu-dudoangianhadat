# Từ Điển Thuật Ngữ & Thư Viện Sử Dụng Trong Dự Án

Tài liệu tra cứu nhanh toàn bộ các **thuật ngữ Machine Learning, thống kê, tối ưu hóa, kỹ thuật hệ thống (C/`ctypes`)** và **các thư viện Python** đang sử dụng trong **Đề tài 8: Hồi quy tuyến tính dự đoán giá nhà đất**, hỗ trợ đọc hiểu mã nguồn, viết báo cáo và trả lời vấn đáp bảo vệ đồ án.

---

## Phần 1. Thuật Ngữ Dữ Liệu & Tiền Xử Lý (Data & Preprocessing)

| Thuật ngữ | Tên tiếng Việt | Giải thích & Ứng dụng trong dự án |
| :--- | :--- | :--- |
| **Feature ($X$)** | Đặc trưng / Biến độc lập | Các thuộc tính đầu vào dùng để dự đoán giá nhà (diện tích, số phòng ngủ, mặt tiền, vị trí, loại đường, pháp lý...). |
| **Target / Label ($y$)** | Biến mục tiêu / Nhãn | Giá trị cần dự đoán — trong dự án là cột `gia_ty_vnd` (giá nhà tính bằng Tỷ VNĐ). |
| **EDA** *(Exploratory Data Analysis)* | Khám phá dữ liệu | Bước kiểm tra tổng quan dữ liệu trước khi huấn luyện: kích thước bảng, giá trị thiếu, phân phối giá, điểm ngoại lai và độ tương quan giữa các biến (Tab 1). |
| **Missing Values** | Giá trị thiếu (`NaN`) | Các ô bị trống do thiếu thông tin khi thu thập dữ liệu. Nếu không xử lý sẽ gây lỗi khi tính toán ma trận. |
| **Imputation** | Điền giá trị thiếu | Kỹ thuật thay thế ô trống bằng giá trị hợp lý. Dự án dùng **Median** (trung vị) cho cột số (ít bị lệch bởi ngoại lai hơn trung bình) và **Mode** (giá trị xuất hiện nhiều nhất) cho cột phân loại. |
| **Outlier** | Điểm ngoại lai | Mẫu dữ liệu bất thường, lệch rất xa mặt bằng chung (vd: nhập nhầm diện tích 600 $m^2$ hoặc giá cao đột biến). Trong Hồi quy tuyến tính, outlier kéo lệch mạnh đường hồi quy do hàm MSE bình phương sai số. |
| **IQR** *(Interquartile Range)* | Khoảng tứ phân vị | $\text{IQR} = Q_3 - Q_1$ (hiệu giữa phân vị 75% và 25%). Dự án phát hiện ngoại lai là các điểm nằm ngoài khoảng $[Q_1 - 1.5\cdot\text{IQR},\; Q_3 + 1.5\cdot\text{IQR}]$. |
| **Pearson Correlation ($r$)** | Hệ số tương quan Pearson | Đo mức độ quan hệ tuyến tính giữa hai biến số trong đoạn $[-1, 1]$: gần $+1$ là tương quan thuận mạnh (diện tích tăng → giá tăng), gần $-1$ là tương quan nghịch (xa trung tâm → giá giảm), gần $0$ là ít tương quan tuyến tính. |
| **Heatmap** | Bản đồ nhiệt | Biểu đồ tô màu ma trận tương quan giúp nhìn nhanh cặp biến nào ảnh hưởng mạnh đến giá nhà hoặc tương quan cao với nhau. |
| **Categorical Variable** | Biến phân loại / Định danh | Biến mang giá trị chữ/nhóm thay vì số đo (vd: `vi_tri`, `loai_duong`, `phap_ly`). Cần mã hóa sang số trước khi đưa vào mô hình. |
| **One-Hot Encoding** | Mã hóa One-Hot | Biến mỗi giá trị phân loại thành một cột nhị phân `0` hoặc `1`. Dự án bật quy tắc **`drop_first=True`** (bỏ 1 mức làm chuẩn tham chiếu) để tránh **đa cộng tuyến hoàn hảo (Dummy Variable Trap)**. |
| **Feature Scaling** | Chuẩn hóa thang đo đặc trưng | Đưa các biến có đơn vị khác nhau (vd: `nam_xay_dung` ~ 2020 vs. `so_tang` ~ 2 vs. One-Hot `0/1`) về cùng thang đo để Gradient Descent hội tụ nhanh và không bị phân kỳ. |
| **StandardScaler (Z-score)** | Chuẩn hóa chuẩn | Biến đổi $x' = \frac{x - \mu}{\sigma}$ để mỗi đặc trưng có trung bình bằng `0` và độ lệch chuẩn bằng `1`. Phù hợp nhất cho Gradient Descent, Ridge và Lasso. |
| **MinMaxScaler** | Chuẩn hóa Min-Max | Biến đổi $x' = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$ đưa dữ liệu về đoạn $[0, 1]$. |
| **Train / Test Split** | Chia tập Huấn luyện / Kiểm thử | Tách dữ liệu thành tập **Train** (vd: 80%) để học trọng số và tập **Test** (20%) chưa từng thấy để đánh giá khả năng tổng quát hóa. |
| **Data Leakage** | Rò rỉ dữ liệu | Lỗi dùng thông tin từ tập Test khi tiền xử lý (vd: tính `mean/std` của StandardScaler trên toàn bộ dữ liệu trước khi chia). Dự án tránh lỗi này bằng cách **chỉ `fit` scaler trên tập Train**, sau đó mới `transform` tập Test. |
| **Random Seed (`random_state`)** | Hạt giống ngẫu nhiên | Số nguyên cố định (vd: `42`) giúp kết quả sinh dữ liệu và chia Train/Test giống hệt nhau mỗi lần chạy lại. |

---

## Phần 2. Thuật Ngữ Thuật Toán Hồi Quy & Tối Ưu Hóa

| Thuật ngữ | Tên tiếng Việt | Giải thích & Công thức trong dự án |
| :--- | :--- | :--- |
| **Linear Regression** | Hồi quy tuyến tính | Mô hình biểu diễn đầu ra là tổ hợp tuyến tính của các đặc trưng: $\hat{y} = Xw + b = w_1 x_1 + w_2 x_2 + \dots + w_d x_d + b$. |
| **Weights ($w$) / Coefficients** | Trọng số / Hệ số hồi quy | Mức độ thay đổi của giá dự đoán khi đặc trưng tương ứng tăng 1 đơn vị (khi giữ nguyên các đặc trưng khác). |
| **Bias ($b$) / Intercept** | Hệ số chặn | Giá trị dự đoán cơ sở khi tất cả đặc trưng (sau chuẩn hóa) bằng `0`. |
| **OLS** *(Ordinary Least Squares)* | Bình phương tối thiểu | Phương pháp tìm $w, b$ sao cho tổng bình phương sai số giữa thực tế và dự đoán là nhỏ nhất. `scikit-learn` giải OLS bằng phân rã ma trận **SVD** (nghiệm giải tích trực tiếp, không cần lặp). |
| **Loss Function** | Hàm mất mát | Hàm đo mức độ "sai" của mô hình trên tập huấn luyện. Dự án tối ưu hàm **MSE**: $L(w, b) = \frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2$. |
| **Gradient** | Vector đạo hàm riêng | Vector chỉ hướng tăng nhanh nhất của hàm mất mát: $\nabla_w L = \frac{2}{n}X^T(\hat{y} - y)$, $\nabla_b L = \frac{2}{n}\sum(\hat{y} - y)$. Đi ngược hướng gradient giúp giảm hàm mất mát. |
| **Batch Gradient Descent** | Hạ gradient theo toàn bộ lô | Thuật toán lặp tính gradient trên toàn bộ $n$ mẫu Train ở mỗi bước rồi cập nhật: $w \leftarrow w - \alpha \nabla_w L$, $b \leftarrow b - \alpha \nabla_b L$. Được tự cài đặt trong `src/custom_gd.py` và `src/c_core/gd_core.c`. |
| **Learning Rate ($\alpha$)** | Tốc độ học | Siêu tham số quy định độ lớn mỗi bước nhảy cập nhật trọng số. $\alpha$ quá nhỏ → hội tụ chậm; $\alpha$ quá lớn → nhảy vượt đáy gây **phân kỳ (Divergence / NaN)**. |
| **Iteration / Epoch** | Vòng lặp huấn luyện | Một lần duyệt toàn bộ tập Train để tính gradient và cập nhật $w, b$ (với Batch Gradient Descent, 1 iteration = 1 epoch). |
| **Hyperparameter** | Siêu tham số | Tham số do người dùng thiết lập trước khi huấn luyện (vd: `learning_rate`, `n_iters`, bậc đa thức `degree`, hệ số phạt `alpha` của Ridge/Lasso), khác với tham số mô hình tự học ($w, b$). |
| **Polynomial Regression** | Hồi quy đa thức | Mở rộng không gian đặc trưng bằng các lũy thừa và tích chéo bậc $d$ (vd: $x_1^2, x_1 x_2, x_2^2\dots$) để học quan hệ phi tuyến, nhưng vẫn giải bằng hồi quy tuyến tính trên không gian đặc trưng mới. |
| **Underfitting** | Chưa khớp | Mô hình quá đơn giản, không học được quy luật dữ liệu → sai số cao trên **cả tập Train và Test**. |
| **Overfitting** | Quá khớp | Mô hình quá phức tạp (vd: đa thức bậc 4 với 329 đặc trưng), học thuộc cả nhiễu trong tập Train → sai số **Train rất thấp** nhưng sai số **Test tăng vọt**. |
| **Regularization** | Chính quy hóa | Kỹ thuật cộng thêm thành phần phạt độ lớn trọng số vào hàm mất mát để hạn chế trọng số phình to và giảm Overfitting. |
| **Ridge Regression (L2)** | Hồi quy Ridge | Thêm phạt bình phương trọng số: $L_{\text{Ridge}} = \text{MSE} + \alpha\sum w_j^2$. Co nhỏ đều các trọng số giúp mô hình mượt và ổn định hơn nhưng không đưa trọng số về đúng `0`. |
| **Lasso Regression (L1)** | Hồi quy Lasso | Thêm phạt trị tuyệt đối trọng số: $L_{\text{Lasso}} = \text{MSE} + \alpha\sum |w_j|$. Có tính chất tạo độ thưa (**Sparsity**) — ép trọng số các đặc trưng ít quan trọng về đúng `0` (kiêm chức năng **Feature Selection**). |

---

## Phần 3. Thuật Ngữ Đánh Giá Mô Hình (Evaluation Metrics)

| Chỉ số / Khái niệm | Công thức | Ý nghĩa & Cách đọc kết quả |
| :--- | :--- | :--- |
| **MAE** *(Mean Absolute Error)* | $\frac{1}{n}\sum \|y_i - \hat{y}_i\|$ | Sai số tuyệt đối trung bình, cùng đơn vị với giá nhà (**Tỷ VNĐ**). Ví dụ MAE = `0.27` nghĩa là trung bình dự đoán lệch khoảng `270 triệu VNĐ`. |
| **RMSE** *(Root Mean Squared Error)* | $\sqrt{\frac{1}{n}\sum (y_i - \hat{y}_i)^2}$ | Căn bậc hai của MSE, cùng đơn vị **Tỷ VNĐ**. Vì bình phương sai số trước khi lấy trung bình nên RMSE **phạt nặng các dự đoán lệch lớn** hơn MAE (luôn có $\text{RMSE} \ge \text{MAE}$). |
| **$R^2$** *(Coefficient of Determination)* | $1 - \frac{\sum (y_i - \hat{y}_i)^2}{\sum (y_i - \bar{y})^2}$ | Hệ số xác định — tỷ lệ phương sai của giá nhà được mô hình giải thích. $R^2 = 0.95$ nghĩa là mô hình giải thích được ~95% biến thiên của giá nhà; $R^2 = 1$ là hoàn hảo; $R^2 \le 0$ là mô hình tệ hơn cả việc luôn đoán giá trung bình. |
| **MAPE (%)** *(Mean Absolute Percentage Error)* | $\frac{100\%}{n}\sum \left\|\frac{y_i - \hat{y}_i}{y_i}\right\|$ | Sai số tương đối trung bình theo phần trăm (vd: ~`5%`), giúp dễ đánh giá độ chính xác bất kể căn nhà rẻ hay đắt. |
| **Residual** *(Phần dư)* | $e_i = y_i - \hat{y}_i$ | Độ chênh lệch giữa giá thực tế và giá dự đoán. Mô hình tuyến tính tốt sẽ có phần dư phân bố đối xứng quanh `0` gần giống phân phối chuẩn. |
| **Actual vs. Predicted Plot** | Trục $X$: $y_i$, Trục $Y$: $\hat{y}_i$ | Biểu đồ phân tán kèm đường chéo chuẩn $y = x$. Các điểm càng bám sát đường $y = x$, mô hình dự đoán càng chính xác. |
| **Contribution Breakdown** | $\hat{y} = b + \sum w_j x_j$ | Phân rã giá dự đoán của 1 căn nhà cụ thể thành từng phần cộng/trừ theo từng thuộc tính (Tab 4), giúp người dùng hiểu lý do mô hình đưa ra mức giá đó. |

---

## Phần 4. Thuật Ngữ Kỹ Thuật Hệ Thống, Lõi C & Hiệu Năng

| Thuật ngữ | Giải thích trong dự án |
| :--- | :--- |
| **Ngôn ngữ thông dịch vs. biên dịch** | Python thực thi qua trình thông dịch nên vòng lặp `for` thuần chạy chậm hơn nhiều so với ngôn ngữ biên dịch thẳng ra mã máy như **C** (`gd_core.c`). |
| **Shared / Dynamic Library (`.dll`, `.so`, `.dylib`)** | Thư viện mã máy đã biên dịch sẵn mà chương trình khác (Python) có thể nạp vào bộ nhớ khi chạy: `.dll` trên Windows, `.so` trên Linux, `.dylib` trên macOS. |
| **`ctypes` (FFI – Foreign Function Interface)** | Thư viện chuẩn có sẵn của Python cho phép nạp trực tiếp file `.dll`/`.so` và gọi hàm C mà không cần viết C extension phức tạp. |
| **`argtypes` & `restype`** | Thuộc tính khai báo kiểu dữ liệu tham số đầu vào và giá trị trả về của hàm C trong `ctypes` (vd: `POINTER(c_double)`, `c_int`) để tránh lỗi tràn/lệch bộ nhớ. |
| **Row-major & Contiguous Memory** | Cách lưu trữ ma trận 2D thành một mảng 1D liên tiếp từng hàng trong RAM (`np.ascontiguousarray(..., dtype=np.float64)`). Giúp con trỏ `double*` trong C đọc trực tiếp dữ liệu NumPy mà **không sao chép thừa** và tận dụng tối đa CPU Cache. |
| **Cờ biên dịch `/O2`, `-O3`, `/MT`** | `/O2` (MSVC) và `-O3` (GCC/Clang) bật tối ưu hóa tốc độ mã máy; `/MT` liên kết tĩnh thư viện C runtime vào `gd_core.dll` để chạy độc lập trên các máy Windows khác không cần cài thêm Visual C++ Redistributable. |
| **Benchmark & Speedup** | Đo thời gian thực thi lặp lại nhiều lần rồi lấy **trung vị (median)** để tránh nhiễu hệ điều hành. Hệ số tăng tốc $\text{Speedup} = \frac{T_{\text{NumPy}}}{T_{\text{C}}}$ cho biết bản C nhanh hơn NumPy bao nhiêu lần. |
| **Độ chính xác máy (`float64` / `double`)** | Chuẩn số thực 64-bit IEEE 754 có độ chính xác ~15–17 chữ số thập phân. Sai lệch giữa lõi C và NumPy trong dự án chỉ khoảng $10^{-16}$, chứng minh hai bản cài đặt tương đương toán học tuyệt đối. |

---

## Phần 5. Từ Điển Các Thư Viện & Công Cụ Đang Dùng

### 5.1. Thư viện cài qua `requirements.txt`

| Thư viện | Mô tả ngắn gọn | Vai trò cụ thể trong dự án | File sử dụng |
| :--- | :--- | :--- | :--- |
| **`numpy`** | Thư viện tính toán mảng đa chiều và đại số tuyến tính hiệu năng cao cho Python. | Cài đặt toàn bộ thuật toán **Gradient Descent tự viết** (`X @ w`, `X.T @ error`), chuẩn hóa thủ công, sinh dữ liệu ngẫu nhiên, quản lý vùng nhớ liên tiếp cho `ctypes`. | `src/custom_gd.py`, `src/preprocessing.py`, `src/c_core/c_gd_wrapper.py`, `data/generate_dataset.py`, `app.py` |
| **`pandas`** | Thư viện xử lý dữ liệu dạng bảng (`DataFrame`, `Series`) như Excel/SQL trong Python. | Đọc/ghi file CSV nhà đất Trà Vinh, thống kê thiếu dữ liệu, lọc khu vực, tính ma trận tương quan, ghép cột One-Hot, định dạng bảng hiển thị. | `data/generate_dataset.py`, `src/preprocessing.py`, `src/evaluation.py`, `src/models.py`, `app.py` |
| **`scikit-learn`** (`sklearn`) | Thư viện Machine Learning chuẩn mực và phổ biến nhất của Python. | Cung cấp `train_test_split`, `LinearRegression` (đối chiếu với bản tự cài đặt), `PolynomialFeatures`, `Ridge`, `Lasso`, `Pipeline`, `StandardScaler` và các hàm đo `mean_absolute_error`, `mean_squared_error`, `r2_score`. | `src/preprocessing.py`, `src/models.py`, `src/evaluation.py`, `src/c_core/c_gd_wrapper.py` |
| **`streamlit`** | Framework tạo ứng dụng web tương tác cho Data Science / ML chỉ bằng mã Python. | Xây dựng toàn bộ giao diện web 6 tab, sidebar điều chỉnh siêu tham số, form nhập liệu dự đoán, thanh trượt, tải file CSV và cache dữ liệu (`@st.cache_data`). | `app.py` |
| **`plotly`** | Thư viện vẽ biểu đồ tương tác trên web (phóng to, rê chuột xem giá trị, lọc chú giải). | Vẽ toàn bộ biểu đồ tương tác trong ứng dụng web: Histogram, Boxplot, Scatter, Heatmap, đường cong Loss, đường Overfitting 2D, biểu đồ trọng số và Benchmark. | `app.py` |
| **`matplotlib`** | Thư viện vẽ đồ thị tĩnh nền tảng của hệ sinh thái Python. | Vẽ các biểu đồ phân tích trong file Jupyter Notebook báo cáo (dễ lưu ảnh PNG chất lượng cao chèn vào Word/Slide). | `notebooks/phan_tich_du_doan_gia_nha.ipynb` |
| **`seaborn`** | Thư viện vẽ đồ thị thống kê đẹp mắt xây dựng trên nền `matplotlib`. | Thiết lập giao diện biểu đồ khoa học sạch đẹp trong Jupyter Notebook. | `notebooks/phan_tich_du_doan_gia_nha.ipynb` |
| **`nbformat`** | Thư viện chuẩn đọc/ghi và xác thực cấu trúc file `.ipynb` (Jupyter Notebook). | Đảm bảo file notebook báo cáo tương thích chuẩn định dạng Jupyter v4.5. | `notebooks/phan_tich_du_doan_gia_nha.ipynb` |

### 5.2. Thư viện chuẩn có sẵn của Python (Standard Library — không cần cài thêm)

| Module chuẩn | Vai trò cụ thể trong dự án | File sử dụng |
| :--- | :--- | :--- |
| **`ctypes`** | Nạp file `gd_core.dll` / `libgd_core.so`, ánh xạ kiểu dữ liệu và gọi trực tiếp hàm `gd_fit`, `gd_predict` viết bằng C. | `src/c_core/c_gd_wrapper.py` |
| **`pathlib`** | Xử lý đường dẫn tệp/thư mục an toàn, độc lập hệ điều hành (Windows dùng `\`, Linux/macOS dùng `/`). | `app.py`, `data/generate_dataset.py`, `src/c_core/build_c.py`, `src/c_core/c_gd_wrapper.py` |
| **`subprocess`** | Gọi trình biên dịch C (`cl.exe`, `gcc`, `clang`, `zig`) từ script Python để biên dịch tự động `gd_core.c`. | `src/c_core/build_c.py` |
| **`dataclasses`** | Định nghĩa gọn gàng các cấu trúc dữ liệu `EDASummary` và `PreparedData`. | `src/preprocessing.py` |
| **`time`** (`perf_counter`) | Đồng hồ độ phân giải cao (mức micro-giây/nano-giây) dùng để đo chính xác thời gian huấn luyện và chạy Benchmark tốc độ. | `src/custom_gd.py`, `src/models.py`, `src/c_core/c_gd_wrapper.py` |
| **`platform` / `shutil` / `os`** | Nhận diện hệ điều hành (Windows/Linux/macOS), tìm trình biên dịch có sẵn và cấu hình biến môi trường khi biên dịch C. | `src/c_core/build_c.py`, `src/c_core/c_gd_wrapper.py` |

### 5.3. Công cụ môi trường & biên dịch

| Công cụ | Giải thích |
| :--- | :--- |
| **`venv`** (`.venv/`) | Môi trường ảo tách biệt các thư viện của dự án này khỏi hệ thống Python chung của máy, tránh xung đột phiên bản gói. |
| **`pip`** | Trình quản lý gói mặc định của Python dùng để tải và cài thư viện từ kho PyPI qua `requirements.txt`. |
| **MSVC (`cl.exe`) / GCC / Clang** | Trình biên dịch ngôn ngữ C chuyển mã nguồn `src/c_core/gd_core.c` sang thư viện mã máy (`gd_core.dll` trên Windows hoặc `libgd_core.so` trên Linux). |
