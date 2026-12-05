"""
Nội dung phần đầu quyển, Mở đầu, Chương 1 (Tổng quan) và Chương 2 (Cơ sở lý thuyết)
cho Báo cáo Thực tập Đồ án Chuyên ngành – Đề tài 8: Hồi quy tuyến tính dự đoán giá nhà đất.
"""

from pathlib import Path
from typing import Dict

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from thesis.docx_helpers import (
    add_body,
    add_bullet,
    add_chapter_heading,
    add_cover_page,
    add_formula,
    add_h2,
    add_h3,
    add_page_number_footer,
    add_styled_table,
    add_toc_field,
    apply_cover_page_border,
    set_page_number_format,
    setup_section_margins,
)


def _add_review_page(doc: Document, title: str, signer_title: str) -> None:
    add_chapter_heading(doc, title, page_break_before=True)
    for _ in range(18):
        p = doc.add_paragraph(style="Normal")
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.4
        r = p.add_run("." * 105)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12.5)

    p_date = doc.add_paragraph(style="Normal")
    p_date.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_date.paragraph_format.space_before = Pt(12)
    p_date.paragraph_format.space_after = Pt(4)
    rd = p_date.add_run("Vĩnh Long, ngày ..... tháng ..... năm 2026")
    rd.font.name = "Times New Roman"
    rd.font.size = Pt(13)
    rd.italic = True

    p_sig = doc.add_paragraph(style="Normal")
    p_sig.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sig.paragraph_format.right_indent = Cm(1.0)
    p_sig.paragraph_format.space_before = Pt(2)
    p_sig.paragraph_format.space_after = Pt(2)
    rs1 = p_sig.add_run(f"{signer_title}\n")
    rs1.font.name = "Times New Roman"
    rs1.font.size = Pt(13)
    rs1.bold = True
    rs2 = p_sig.add_run("(Ký và ghi rõ họ tên)")
    rs2.font.name = "Times New Roman"
    rs2.font.size = Pt(12)
    rs2.italic = True


def build_front_matter(doc: Document, logo_path: Path, stats: Dict) -> None:
    """Xây dựng phần Bìa chính, Bìa phụ và toàn bộ phần mở đầu quyển (đánh số La Mã i, ii...)."""
    # Section 1: Bìa chính (có khung viền kép)
    sec_cover = doc.sections[0]
    setup_section_margins(sec_cover)
    apply_cover_page_border(sec_cover, double_border=True)
    add_cover_page(doc, logo_path, is_main_cover=True)

    # Section 2: Bìa phụ (không khung viền, không số trang)
    sec_subcover = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section_margins(sec_subcover)
    sec_subcover.footer.is_linked_to_previous = False
    add_cover_page(doc, logo_path, is_main_cover=False)

    # Section 3: Phần mở đầu quyển (đánh số trang La Mã nhỏ i, ii, iii ở góc phải dưới)
    sec_front = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section_margins(sec_front)
    set_page_number_format(sec_front, num_fmt="lowerRoman", start=1)
    add_page_number_footer(sec_front)

    # 1. LỜI CAM ĐOAN
    add_chapter_heading(doc, "LỜI CAM ĐOAN", page_break_before=False)
    add_body(
        doc,
        "Tôi xin cam đoan rằng báo cáo Thực tập Đồ án Chuyên ngành với đề tài "
        "“Hồi quy tuyến tính dự đoán giá nhà đất” là công trình nghiên cứu và cài đặt do chính tôi "
        "thực hiện dưới sự hướng dẫn của ThS. Nguyễn Nhứt Lam.",
    )
    add_body(
        doc,
        "Các số liệu thực nghiệm, mã nguồn tự cài đặt bằng Python/NumPy và ngôn ngữ C (ctypes), "
        "cũng như ứng dụng web tương tác Streamlit được trình bày trong báo cáo là trung thực, "
        "có thể kiểm chứng và tái lập trực tiếp thông qua kho mã nguồn GitHub đính kèm. "
        "Mọi tài liệu tham khảo, thư viện mã nguồn mở và công trình liên quan được sử dụng trong "
        "quá trình thực hiện đều đã được trích dẫn đầy đủ và rõ ràng theo đúng quy định.",
    )
    add_body(
        doc,
        "Tôi xin hoàn toàn chịu trách nhiệm trước Khoa Công nghệ thông tin, Trường Kỹ thuật và Công nghệ, "
        "Trường Đại học Trà Vinh về lời cam đoan này.",
    )
    p_s = doc.add_paragraph(style="Normal")
    p_s.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_s.paragraph_format.space_before = Pt(24)
    p_s.paragraph_format.right_indent = Cm(0.8)
    r_s = p_s.add_run("Vĩnh Long, ngày ..... tháng ..... năm 2026\nSinh viên thực hiện\n(Ký và ghi rõ họ tên)\n\n\n\n[Họ và tên sinh viên]")
    r_s.font.name = "Times New Roman"
    r_s.font.size = Pt(13)

    # 2. LỜI CẢM ƠN
    add_chapter_heading(doc, "LỜI CẢM ƠN", page_break_before=True)
    add_body(
        doc,
        "Trong suốt thời gian học tập tại Trường Đại học Trà Vinh và quá trình thực hiện Thực tập Đồ án "
        "Chuyên ngành, tôi đã nhận được rất nhiều sự quan tâm, chỉ dẫn tận tình và tạo điều kiện thuận lợi "
        "từ quý thầy cô, gia đình và bạn bè.",
    )
    add_body(
        doc,
        "Trước hết, tôi xin bày tỏ lòng biết ơn sâu sắc đến Ban Giám hiệu Trường Đại học Trà Vinh, "
        "Ban Lãnh đạo Trường Kỹ thuật và Công nghệ cùng toàn thể quý thầy cô Khoa Công nghệ thông tin "
        "đã truyền đạt nền tảng kiến thức chuyên môn vững chắc về lập trình, cơ sở dữ liệu, cấu trúc dữ liệu "
        "và học máy trong suốt khóa học.",
    )
    add_body(
        doc,
        "Đặc biệt, tôi xin gửi lời cảm ơn chân thành đến ThS. Nguyễn Nhứt Lam – Giảng viên hướng dẫn đồ án – "
        "người đã định hướng đề tài sát thực tiễn, góp ý chi tiết về mặt toán học lẫn kỹ thuật cài đặt "
        "(từ cài đặt Gradient Descent bằng NumPy, tối ưu lõi C với ctypes cho đến chuẩn hóa quy trình thực nghiệm) "
        "và luôn động viên để tôi hoàn thiện sản phẩm một cách chỉn chu nhất.",
    )
    add_body(
        doc,
        "Cuối cùng, tôi xin cảm ơn gia đình và các bạn sinh viên lớp DX23TT80161 đã luôn đồng hành, hỗ trợ "
        "và chia sẻ kinh nghiệm trong suốt quá trình thực hiện đề tài. Dù đã rất nỗ lực, báo cáo khó tránh khỏi "
        "những thiếu sót nhất định; tôi rất mong nhận được những ý kiến đóng góp quý báu từ quý thầy cô trong "
        "Hội đồng để tiếp tục hoàn thiện kiến thức và kỹ năng nghề nghiệp.",
    )
    add_body(doc, "Xin chân thành cảm ơn!", indent=False, italic=True, align=WD_ALIGN_PARAGRAPH.RIGHT)

    # 3 & 4. NHẬN XÉT GVHD & GV CHẤM
    _add_review_page(doc, "NHẬN XÉT CỦA GIẢNG VIÊN HƯỚNG DẪN", "Giảng viên hướng dẫn")
    _add_review_page(doc, "NHẬN XÉT CỦA GIẢNG VIÊN CHẤM ĐỒ ÁN", "Giảng viên chấm đồ án")

    # 5. MỤC LỤC (Trường TOC tự động)
    add_chapter_heading(doc, "MỤC LỤC", page_break_before=True)
    add_toc_field(doc)

    # 6. DANH MỤC CHỮ VIẾT TẮT (xếp theo bảng chữ cái A-Z đúng quy định)
    add_chapter_heading(doc, "DANH MỤC CHỮ VIẾT TẮT", page_break_before=True)
    add_styled_table(
        doc,
        "Bảng 0.1. Danh mục các chữ viết tắt sử dụng trong đồ án",
        ["Chữ viết tắt", "Tiếng Anh đầy đủ", "Nghĩa tiếng Việt"],
        [
            ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"],
            ["AVM", "Automated Valuation Model", "Mô hình định giá bất động sản tự động"],
            ["CPU", "Central Processing Unit", "Bộ xử lý trung tâm"],
            ["CSV", "Comma-Separated Values", "Định dạng tệp dữ liệu phân cách bằng dấu phẩy"],
            ["DLL", "Dynamic Link Library", "Thư viện liên kết động trên Windows"],
            ["EDA", "Exploratory Data Analysis", "Khám phá và phân tích dữ liệu sơ bộ"],
            ["FFI", "Foreign Function Interface", "Giao diện gọi hàm giữa các ngôn ngữ lập trình"],
            ["GD", "Gradient Descent", "Thuật toán tối ưu hóa hạ gradient"],
            ["IQR", "Interquartile Range", "Khoảng tứ phân vị (Q3 − Q1)"],
            ["L1 / L2", "L1-norm / L2-norm Regularization", "Chính quy hóa theo chuẩn L1 (Lasso) / L2 (Ridge)"],
            ["MAE", "Mean Absolute Error", "Sai số tuyệt đối trung bình"],
            ["MAPE", "Mean Absolute Percentage Error", "Sai số phần trăm tuyệt đối trung bình"],
            ["ML", "Machine Learning", "Học máy"],
            ["MSE", "Mean Squared Error", "Sai số bình phương trung bình"],
            ["MSVC", "Microsoft Visual C++", "Trình biên dịch C/C++ của Microsoft"],
            ["OLS", "Ordinary Least Squares", "Phương pháp bình phương tối thiểu thông thường"],
            ["RMSE", "Root Mean Squared Error", "Căn bậc hai sai số bình phương trung bình"],
            ["SVD", "Singular Value Decomposition", "Phân rã giá trị kỳ dị ma trận"],
            ["UI", "User Interface", "Giao diện người dùng"],
            ["VNĐ", "Việt Nam Đồng", "Đơn vị tiền tệ Việt Nam"],
        ],
        col_widths_cm=[2.6, 6.7, 7.2],
        font_size=11.0,
    )

    # 7. DANH MỤC BẢNG BIỂU
    add_chapter_heading(doc, "DANH MỤC BẢNG BIỂU", page_break_before=True)
    add_styled_table(
        doc,
        "Bảng 0.2. Danh mục các bảng biểu trong đồ án",
        ["STT", "Tên bảng biểu", "Chương"],
        [
            ["1", "Bảng 1.1. So sánh các nhóm mô hình Học máy phổ biến trong dự đoán giá bất động sản", "Chương 1"],
            ["2", "Bảng 2.1. Tổng hợp các yếu tố nghiệp vụ chính tác động đến giá nhà đất", "Chương 2"],
            ["3", "Bảng 2.2. So sánh ba phương pháp chuẩn hóa dữ liệu phổ biến", "Chương 2"],
            ["4", "Bảng 2.3. So sánh đặc tính giữa Hồi quy tuyến tính thường, Ridge (L2) và Lasso (L1)", "Chương 2"],
            ["5", "Bảng 2.4. Tổng hợp các chỉ số đánh giá mô hình hồi quy và ý nghĩa thực tiễn", "Chương 2"],
            ["6", "Bảng 2.5. So sánh các framework xây dựng ứng dụng minh họa Học máy bằng Python", "Chương 2"],
            ["7", "Bảng 3.1. Mô tả chi tiết 11 thuộc tính của bộ dữ liệu nhà đất Trà Vinh", "Chương 3"],
            ["8", "Bảng 3.2. Cấu hình mặt bằng đơn giá đất cơ sở theo 12 khu vực tại Trà Vinh", "Chương 3"],
            ["9", "Bảng 3.3. Đặc tả yêu cầu chức năng của ứng dụng Streamlit (6 tab)", "Chương 3"],
            ["10", "Bảng 3.4. Đặc tả cấu trúc cây thư mục Repository theo quy định Khoa CNTT – TVU", "Chương 3"],
            ["11", "Bảng 4.1. Cấu hình môi trường phần cứng và phần mềm thực nghiệm", "Chương 4"],
            ["12", "Bảng 4.2. Thống kê mô tả các thuộc tính số sau làm sạch (n = 475 mẫu)", "Chương 4"],
            ["13", "Bảng 4.3. Thống kê giá trị thiếu và điểm ngoại lai trên bộ dữ liệu thô", "Chương 4"],
            ["14", "Bảng 4.4. Kết quả khảo sát tốc độ học (Learning Rate) trên 800 vòng lặp", "Chương 4"],
            ["15", "Bảng 4.5. Kết quả so sánh ảnh hưởng của chuẩn hóa dữ liệu (α = 0.05, 600 vòng)", "Chương 4"],
            ["16", "Bảng 4.6. Đối chiếu hiệu năng giữa NumPy GD, C Core (ctypes) và scikit-learn", "Chương 4"],
            ["17", "Bảng 4.7. Top 10 đặc trưng có trọng số ảnh hưởng lớn nhất đến giá nhà Trà Vinh", "Chương 4"],
            ["18", "Bảng 4.8. Kết quả thực nghiệm Hồi quy đa thức bậc 1–4: OLS vs. Ridge vs. Lasso", "Chương 4"],
            ["19", "Bảng 4.9. Kết quả Benchmark tốc độ C (ctypes) vs. NumPy GD vs. scikit-learn", "Chương 4"],
            ["20", "Bảng 4.10. Kết quả thử nghiệm dự đoán giá cho 4 kịch bản nhà đất thực tế tại Trà Vinh", "Chương 4"],
        ],
        col_widths_cm=[1.5, 12.2, 2.8],
        font_size=11.0,
    )

    # 8. DANH MỤC HÌNH ẢNH, SƠ ĐỒ
    add_chapter_heading(doc, "DANH MỤC HÌNH ẢNH, SƠ ĐỒ", page_break_before=True)
    add_styled_table(
        doc,
        "Bảng 0.3. Danh mục các hình ảnh và sơ đồ trong đồ án",
        ["STT", "Tên hình ảnh / sơ đồ", "Chương"],
        [
            ["1", "Hình 3.1. Lược đồ Use Case tổng quát của hệ thống dự đoán giá nhà đất", "Chương 3"],
            ["2", "Hình 3.2. Sơ đồ kiến trúc phân tầng của hệ thống ứng dụng", "Chương 3"],
            ["3", "Hình 3.3. Sơ đồ luồng tiền xử lý và huấn luyện chống rò rỉ dữ liệu", "Chương 3"],
            ["4", "Hình 3.4. Sơ đồ tuần tự cho chức năng Dự đoán giá nhà và Giải thích yếu tố", "Chương 3"],
            ["5", "Hình 4.1. Phân phối giá nhà đất Trà Vinh trước và sau lọc ngoại lai 1.5×IQR", "Chương 4"],
            ["6", "Hình 4.2. Quan hệ Diện tích – Giá bán và Phân bố giá theo 12 khu vực Trà Vinh", "Chương 4"],
            ["7", "Hình 4.3. Ma trận tương quan Pearson giữa các thuộc tính số và giá nhà", "Chương 4"],
            ["8", "Hình 4.4. Đường cong hội tụ hàm mất mát MSE của NumPy GD và C Core GD", "Chương 4"],
            ["9", "Hình 4.5. So sánh đường cong hội tụ theo Learning Rate và chuẩn hóa dữ liệu", "Chương 4"],
            ["10", "Hình 4.6. Biểu đồ Giá thực tế vs. Giá dự đoán và Phân phối phần dư Residuals", "Chương 4"],
            ["11", "Hình 4.7. Biểu đồ Top 15 đặc trưng có trọng số lớn nhất trong mô hình tuyến tính", "Chương 4"],
            ["12", "Hình 4.8. Minh họa hiện tượng Overfitting theo bậc đa thức (đa biến và 2D)", "Chương 4"],
            ["13", "Hình 4.9. Ảnh hưởng của siêu tham số phạt α lên Ridge/Lasso và tính thưa Sparsity", "Chương 4"],
            ["14", "Hình 4.10. Benchmark thời gian huấn luyện và Speedup giữa C (ctypes) và NumPy", "Chương 4"],
            ["15", "Hình 4.11. Minh họa phân rã đóng góp từng yếu tố cho căn nhà phố Phường 1", "Chương 4"],
        ],
        col_widths_cm=[1.5, 12.2, 2.8],
        font_size=11.0,
    )

    # 9. TÓM TẮT ĐỒ ÁN
    np_te = stats["models_linear"]["numpy_gd"]["test"]
    c_te = stats["models_linear"]["c_gd"]["test"]
    sk_te = stats["models_linear"]["sklearn_lr"]["test"]
    eda = stats["eda"]

    add_chapter_heading(doc, "TÓM TẮT ĐỒ ÁN", page_break_before=True)
    add_body(
        doc,
        "Định giá bất động sản là bài toán có ý nghĩa thực tiễn cao đối với người mua, người bán, "
        "tổ chức tín dụng và cơ quan quản lý đất đai. Tuy nhiên, quá trình định giá truyền thống "
        "thường phụ thuộc nhiều vào cảm tính, mất nhiều thời gian khảo sát và thiếu tính minh bạch. "
        "Đồ án này tập trung nghiên cứu thuật toán Hồi quy tuyến tính (Linear Regression) cùng các "
        "kỹ thuật mở rộng nhằm xây dựng hệ thống dự đoán giá nhà đất có khả năng giải thích rõ ràng "
        "tác động của từng thuộc tính bất động sản.",
    )
    add_body(
        doc,
        f"Về hướng tiếp cận và phương pháp giải quyết, đồ án triển khai trọn vẹn quy trình khoa học "
        f"dữ liệu trên bộ dữ liệu nhà đất Trà Vinh gồm {eda['n_rows_raw']} mẫu và {eda['n_cols']} thuộc tính "
        f"(diện tích, số phòng ngủ, số WC, số tầng, mặt tiền, khoảng cách trung tâm, năm xây dựng, "
        f"vị trí theo 12 phường/xã/huyện, loại đường và pháp lý). Dữ liệu được khám phá (EDA), "
        f"điền khuyết {eda['total_missing']} ô thiếu bằng trung vị/mode, lọc {eda['total_outlier_rows']} điểm ngoại lai "
        f"theo quy tắc 1.5×IQR, mã hóa One-Hot và chuẩn hóa không rò rỉ dữ liệu (Data Leakage Prevention). "
        f"Lõi thuật toán Hồi quy tuyến tính bằng Batch Gradient Descent được tự cài đặt hoàn toàn bằng "
        f"NumPy và tiếp tục hiện thực hóa bằng ngôn ngữ C thuần biên dịch sang thư viện động (gd_core.dll) "
        f"gọi từ Python qua ctypes. Kết quả được đối chiếu chặt chẽ với LinearRegression của scikit-learn "
        f"và mở rộng khảo sát Hồi quy đa thức, hiện tượng Overfitting cùng hai kỹ thuật chính quy hóa "
        f"Ridge (L2) và Lasso (L1).",
    )
    add_body(
        doc,
        f"Kết quả thực nghiệm trên tập kiểm thử (95 mẫu) cho thấy mô hình tự cài đặt bằng NumPy và "
        f"lõi C (ctypes) đạt sai số MAE = {np_te['MAE']:.4f} tỷ VNĐ, RMSE = {np_te['RMSE']:.4f} tỷ VNĐ, "
        f"hệ số xác định R² = {np_te['R2']:.4f} (MAPE = {np_te['MAPE (%)']:.2f}%), trùng khớp toán học "
        f"với nhau đến độ chính xác máy (sai lệch trọng số 1.39×10⁻¹⁶) và tiệm cận rất sát nghiệm giải tích "
        f"của scikit-learn (R² = {sk_te['R2']:.4f}). Lõi C đạt tốc độ nhanh gấp 2,32 lần NumPy trên tập "
        f"nhà đất thực tế (18,41 ms so với 42,69 ms) và 2,15 lần trên bài toán benchmark N = 500. "
        f"Ở thực nghiệm đa thức bậc 4 (329 đặc trưng), Ridge và Lasso khắc phục hiệu quả hiện tượng "
        f"Overfitting nghiêm trọng của OLS (giảm Test RMSE từ 2,2922 tỷ xuống còn 0,6162 tỷ và 0,6536 tỷ). "
        f"Toàn bộ hệ thống được tích hợp thành ứng dụng web tương tác Streamlit gồm 6 tab chức năng, "
        f"cho phép nhập thông tin nhà đất nhận ngay giá dự đoán kèm giải thích mức đóng góp từng yếu tố.",
    )


def build_intro_and_ch1_ch2(doc: Document, stats: Dict) -> None:
    """Xây dựng phần Nội dung chính: MỞ ĐẦU, CHƯƠNG 1 và CHƯƠNG 2 (đánh số trang Ả-rập bắt đầu từ 1)."""
    # Section 4: Nội dung chính bắt đầu đánh số trang 1, 2, 3... ở góc phải dưới
    sec_main = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_section_margins(sec_main)
    set_page_number_format(sec_main, num_fmt="decimal", start=1)
    add_page_number_footer(sec_main)

    # ==========================================================================
    # MỞ ĐẦU (Bám sát 4/4 tiêu chí Rubric Mục 2)
    # ==========================================================================
    add_chapter_heading(doc, "MỞ ĐẦU", page_break_before=False)

    add_h2(doc, "1. Lý do chọn đề tài")
    add_body(
        doc,
        "Bất động sản là một trong những loại tài sản có giá trị kinh tế lớn nhất đối với mỗi cá nhân, "
        "hộ gia đình và doanh nghiệp. Trong bối cảnh đô thị hóa diễn ra nhanh chóng tại khu vực Đồng bằng "
        "sông Cửu Long nói chung và tỉnh Trà Vinh nói riêng, nhu cầu mua bán, chuyển nhượng, thế chấp "
        "tài sản bảo đảm và quy hoạch phát triển nhà ở ngày càng gia tăng. Tuy nhiên, việc xác định "
        "giá trị hợp lý của một căn nhà hay thửa đất trên thực tế vẫn phụ thuộc phần lớn vào kinh nghiệm "
        "chủ quan của môi giới, thông tin truyền miệng rời rạc hoặc quy trình thẩm định giá thủ công "
        "tốn kém thời gian và chi phí.",
    )
    add_body(
        doc,
        "Sự phát triển mạnh mẽ của Khoa học dữ liệu (Data Science) và Học máy (Machine Learning) đã "
        "mở ra hướng tiếp cận định giá bất động sản tự động (Automated Valuation Model – AVM), cho phép "
        "ước lượng giá trị nhà đất một cách khách quan, nhanh chóng và có cơ sở định lượng từ dữ liệu "
        "lịch sử giao dịch [1], [14]. Trong số các mô hình học máy có giám sát, Hồi quy tuyến tính "
        "(Linear Regression) giữ vai trò nền tảng quan trọng bậc nhất. Không chỉ đơn giản, hiệu quả "
        "và có nền tảng toán học chặt chẽ, Hồi quy tuyến tính còn sở hữu ưu điểm vượt trội về khả năng "
        "giải thích (interpretability): mỗi trọng số hồi quy cho biết trực tiếp mức tăng hoặc giảm giá "
        "nhà khi thay đổi từng yếu tố như diện tích, số tầng, vị trí hay loại đường [3], [6].",
    )
    add_body(
        doc,
        "Bên cạnh đó, trong thực hành học tập ngành Công nghệ thông tin, nhiều sinh viên thường chỉ dừng "
        "ở mức gọi hàm có sẵn từ thư viện như scikit-learn mà chưa thực sự hiểu rõ cơ chế tối ưu hóa "
        "hàm mất mát, sự nhạy cảm của tốc độ học (learning rate), tác động của chuẩn hóa dữ liệu hay "
        "chi phí thực thi ở tầng bộ nhớ máy tính. Chính vì vậy, việc lựa chọn đề tài “Hồi quy tuyến tính "
        "dự đoán giá nhà đất” kết hợp cả việc tự cài đặt thuật toán Gradient Descent bằng NumPy lẫn ngôn ngữ "
        "C (gọi qua ctypes), khảo sát hiện tượng Overfitting với Hồi quy đa thức – Ridge/Lasso và xây dựng "
        "ứng dụng demo trực quan trên dữ liệu nhà đất Trà Vinh mang lại ý nghĩa kép cả về lý thuyết học thuật "
        "lẫn kỹ năng kỹ nghệ phần mềm thực tiễn.",
    )

    add_h2(doc, "2. Mục tiêu nghiên cứu")
    add_body(
        doc,
        "Mục tiêu tổng quát của đồ án là nghiên cứu toàn diện cơ sở toán học của thuật toán Hồi quy tuyến tính "
        "cùng các biến thể chính quy hóa, cài đặt từ nền tảng bằng NumPy và ngôn ngữ C, đồng thời xây dựng "
        "một ứng dụng web tương tác hoàn chỉnh phục vụ khám phá dữ liệu, thực nghiệm mô hình và dự đoán giá "
        "nhà đất tại địa bàn Trà Vinh. Các mục tiêu cụ thể bao gồm:",
    )
    add_bullet(doc, "Mục tiêu 1 – Quy trình dữ liệu chuẩn mực: ",
               "Xây dựng bộ dữ liệu nhà đất Trà Vinh có cấu trúc thực tế (12 khu vực phường/xã/huyện, "
               "11 thuộc tính) và cài đặt đầy đủ quy trình khám phá dữ liệu (EDA), điền dữ liệu thiếu, "
               "lọc ngoại lai theo IQR, mã hóa One-Hot và chuẩn hóa dữ liệu không gây rò rỉ dữ liệu.")
    add_bullet(doc, "Mục tiêu 2 – Tự cài đặt và đối chiếu thuật toán: ",
               "Tự cài đặt thuật toán Batch Gradient Descent bằng NumPy, vẽ đường cong hàm mất mát MSE, "
               "thực nghiệm khảo sát tốc độ học (learning rate) và ảnh hưởng của chuẩn hóa dữ liệu, sau đó "
               "đối chiếu độ chính xác và trọng số với LinearRegression của thư viện scikit-learn.")
    add_bullet(doc, "Mục tiêu 3 – Đánh giá định lượng toàn diện: ",
               "Đánh giá hiệu năng mô hình bằng hệ thống chỉ số chuẩn gồm MAE, RMSE, R², MAPE; trực quan hóa "
               "biểu đồ giá thực tế so với dự đoán, phân phối phần dư và tầm quan trọng của từng đặc trưng.")
    add_bullet(doc, "Mục tiêu 4 – Thực hiện đầy đủ các hướng mở rộng nâng cao: ",
               "Nghiên cứu Hồi quy đa thức và minh họa hiện tượng Overfitting, áp dụng Ridge (L2) và Lasso (L1) "
               "để kiểm soát quá khớp; đồng thời cài đặt lõi Gradient Descent bằng ngôn ngữ C thuần, biên dịch "
               "thành thư viện động (.dll/.so), tích hợp vào Python qua ctypes và thực hiện benchmark tốc độ.")
    add_bullet(doc, "Mục tiêu 5 – Xây dựng ứng dụng demo hoàn chỉnh: ",
               "Phát triển ứng dụng web tương tác bằng Streamlit gồm 6 phân hệ chức năng, cho phép người dùng "
               "nhập thông tin bất động sản để nhận giá dự đoán, khoảng sai số tham khảo và giải thích đóng góp "
               "từng yếu tố, đóng gói sẵn sàng triển khai bằng script tự động và Docker.")

    add_h2(doc, "3. Đối tượng và phạm vi nghiên cứu")
    add_bullet(doc, "Đối tượng nghiên cứu: ",
               "Thuật toán Hồi quy tuyến tính (OLS và Batch Gradient Descent), Hồi quy đa thức, kỹ thuật "
               "chính quy hóa Ridge/Lasso, cơ chế liên kết Python – C qua ctypes, và bài toán dự đoán giá "
               "bất động sản dân cư dựa trên đặc trưng vật lý, vị trí và pháp lý.")
    add_bullet(doc, "Phạm vi dữ liệu và không gian: ",
               "Tập dữ liệu nhà đất Trà Vinh gồm 500 mẫu mô phỏng sát mặt bằng giao dịch tham khảo tại "
               "9 phường nội ô, xã Long Đức (TP. Trà Vinh) và hai huyện lân cận (Châu Thành, Càng Long); "
               "hệ thống đồng thời hỗ trợ người dùng tải lên tập dữ liệu CSV bất kỳ có cùng cấu trúc bài toán hồi quy.")
    add_bullet(doc, "Phạm vi công nghệ: ",
               "Phát triển trên nền tảng Python 3.12 (NumPy, Pandas, scikit-learn, Plotly, Matplotlib, Streamlit), "
               "ngôn ngữ C chuẩn C99/C11 biên dịch bằng MSVC (Windows) hoặc GCC/Clang (Linux/macOS), quản lý "
               "mã nguồn bằng Git/GitHub và đóng gói môi trường qua venv/Docker.")

    add_h2(doc, "4. Phương pháp nghiên cứu và công cụ thực hiện")
    add_bullet(doc, "Phương pháp nghiên cứu lý thuyết: ",
               "Tổng hợp và phân tích tài liệu khoa học, giáo trình Học máy và Thống kê học [2], [3], [6] để "
               "làm rõ công thức tối ưu hóa, điều kiện hội tụ của Gradient Descent và lý thuyết Bias–Variance.")
    add_bullet(doc, "Phương pháp thực nghiệm so sánh: ",
               "Thiết kế các kịch bản thí nghiệm kiểm soát (thay đổi learning rate, bật/tắt chuẩn hóa, tăng bậc "
               "đa thức, quét tham số phạt α, thay đổi kích thước tập mẫu N từ 500 đến 25.000) để đo đạc định lượng "
               "sai số dự đoán và thời gian thực thi giữa NumPy, lõi C và scikit-learn.")
    add_bullet(doc, "Phương pháp phát triển phần mềm theo mô-đun: ",
               "Tách biệt rõ tầng dữ liệu, tầng tiền xử lý, tầng lõi thuật toán, tầng đánh giá và tầng giao diện "
               "Streamlit; kiểm thử tự động toàn bộ quy trình bằng Python và Streamlit AppTest.")

    add_h2(doc, "5. Bố cục của đồ án")
    add_body(doc, "Ngoài phần Mở đầu, Danh mục tài liệu tham khảo và Phụ lục, nội dung chính của đồ án được cấu trúc thành 5 chương:")
    add_bullet(doc, "Chương 1. Tổng quan: ", "Giới thiệu bối cảnh bài toán định giá bất động sản, hạn chế phương pháp truyền thống, xu hướng AVM và so sánh các hướng nghiên cứu liên quan.")
    add_bullet(doc, "Chương 2. Cơ sở lý thuyết: ", "Trình bày nền tảng Học máy, nghiệp vụ định giá nhà đất, cơ sở toán học của Hồi quy tuyến tính, Gradient Descent, Hồi quy đa thức, Ridge/Lasso, chỉ số đánh giá và các công nghệ sử dụng.")
    add_bullet(doc, "Chương 3. Hiện thực hóa nghiên cứu: ", "Mô tả chi tiết bộ dữ liệu nhà đất Trà Vinh, đặc tả yêu cầu chức năng/phi chức năng, các lược đồ thiết kế hệ thống và chi tiết cài đặt mã nguồn Python, C/ctypes và Streamlit.")
    add_bullet(doc, "Chương 4. Kết quả nghiên cứu: ", "Trình bày toàn bộ kết quả thực nghiệm EDA, hội tụ Gradient Descent, đối chiếu scikit-learn, Overfitting – Ridge/Lasso, Benchmark C vs. NumPy, demo dự đoán và đánh giá hạn chế hệ thống.")
    add_bullet(doc, "Chương 5. Kết luận và hướng phát triển: ", "Tổng kết các kết quả đạt được một cách ngắn gọn và đề xuất các định hướng nghiên cứu mở rộng trong tương lai.")

    # ==========================================================================
    # CHƯƠNG 1. TỔNG QUAN
    # ==========================================================================
    add_chapter_heading(doc, "CHƯƠNG 1. TỔNG QUAN", page_break_before=True)

    add_h2(doc, "1.1. Bối cảnh thị trường bất động sản và bài toán định giá nhà đất")
    add_body(
        doc,
        "Thị trường bất động sản Việt Nam nói chung và khu vực Đồng bằng sông Cửu Long nói riêng đóng "
        "vai trò trụ cột trong tăng trưởng kinh tế và an sinh xã hội. Tại tỉnh Trà Vinh, quá trình đầu tư "
        "mạnh mẽ vào hạ tầng giao thông kết nối vùng (như cầu Đại Ngãi, nâng cấp các tuyến Quốc lộ 53, 54, 60 "
        "và chỉnh trang đô thị TP. Trà Vinh) đã tạo ra sự phân hóa rõ rệt về mặt bằng giá nhà đất giữa các "
        "phường trung tâm (Phường 1, Phường 2, Phường 3), các phường đang mở rộng (Phường 4 đến Phường 9), "
        "khu vực ven đô (Xã Long Đức) và các huyện lân cận (Châu Thành, Càng Long).",
    )
    add_body(
        doc,
        "Khác với hàng hóa tiêu chuẩn hóa có giá niêm yết đồng nhất, mỗi bất động sản là một tài sản "
        "mang tính dị biệt cao (heterogeneous asset). Hai căn nhà nằm trên cùng một tuyến đường vẫn có thể "
        "chênh lệch hàng trăm triệu đến hàng tỷ đồng chỉ vì khác biệt về chiều rộng mặt tiền, kết cấu số tầng, "
        "năm xây dựng, tình trạng sổ hồng riêng hay lộ giới hẻm xe hơi so với hẻm xe máy. Do đó, bài toán "
        "xác định giá trị thị trường hợp lý của một căn nhà dựa trên tập hợp các đặc trưng định lượng và định tính "
        "được xem là bài toán cốt lõi trong lĩnh vực kinh tế bất động sản và công nghệ tài chính (PropTech).",
    )

    add_h2(doc, "1.2. Thực trạng các phương pháp định giá truyền thống và hạn chế")
    add_body(
        doc,
        "Trong thực tế giao dịch hiện nay, việc định giá nhà đất chủ yếu dựa trên ba phương pháp truyền thống "
        "theo Tiêu chuẩn Thẩm định giá Việt Nam: phương pháp so sánh trực tiếp, phương pháp chi phí và "
        "phương pháp thu nhập. Mặc dù có giá trị pháp lý cao trong các hồ sơ vay vốn ngân hàng hoặc đền bù "
        "giải phóng mặt bằng, các phương pháp thủ công này bộc lộ nhiều hạn chế khi ứng dụng trên quy mô rộng:",
    )
    add_bullet(doc, "Phụ thuộc vào cảm tính và kinh nghiệm cá nhân: ",
               "Việc chọn 3–5 tài sản so sánh và ấn định tỷ lệ điều chỉnh phần trăm cho yếu tố vị trí, hẻm hay "
               "chất lượng nhà phụ thuộc nhiều vào nhận định chủ quan của thẩm định viên hoặc môi giới.")
    add_bullet(doc, "Chi phí cao và thời gian phản hồi chậm: ",
               "Một chứng thư thẩm định giá chính thức thường mất từ 3 đến 7 ngày làm việc cùng chi phí dịch vụ "
               "đáng kể, không đáp ứng được nhu cầu tham khảo tức thời của người mua/bán phổ thông.")
    add_bullet(doc, "Khó tổng hợp đồng thời nhiều chiều thông tin: ",
               "Con người gặp khó khăn khi cân bằng chính xác mối quan hệ đồng thời giữa hàng chục biến số "
               "(diện tích, mặt tiền, khoảng cách trung tâm, năm xây dựng, loại đường, khu vực hành chính) trên "
               "hàng trăm giao dịch lịch sử.")
    add_bullet(doc, "Thiếu tính minh bạch và khả năng kiểm chứng: ",
               "Người mua nhà lần đầu khó đánh giá mức giá rao bán trên các sàn thương mại điện tử bất động sản "
               "có bị thổi phồng so với mặt bằng chung của khu vực hay không.")

    add_h2(doc, "1.3. Xu hướng ứng dụng Học máy trong định giá bất động sản tự động (AVM)")
    add_body(
        doc,
        "Để khắc phục các điểm nghẽn nêu trên, nhiều tổ chức tài chính và nền tảng công nghệ bất động sản "
        "trên thế giới (như Zillow với hệ thống Zestimate, Redfin Estimate tại Mỹ hay các nền tảng định giá "
        "nhà đất trực tuyến tại Việt Nam) đã xây dựng Mô hình định giá tự động (Automated Valuation Model – AVM) "
        "dựa trên dữ liệu lớn và Học máy [1], [14]. AVM tiếp nhận dữ liệu đặc trưng của hàng trăm đến hàng triệu "
        "giao dịch lịch sử, học quy luật hình thành giá bằng thuật toán toán học và trả về mức giá ước lượng "
        "chỉ trong vài mili-giây.",
    )
    add_body(
        doc,
        "Một hệ thống AVM hiện đại không chỉ cần độ chính xác cao (sai số MAE, RMSE nhỏ) mà còn ngày càng "
        "đòi hỏi tính minh bạch (Explainable AI – XAI). Người dùng muốn biết rõ tại sao một căn nhà tại "
        "Phường 1, TP. Trà Vinh được hệ thống định giá 8,3 tỷ đồng: diện tích đóng góp bao nhiêu, vị trí trung tâm "
        "cộng thêm bao nhiêu và yếu tố mặt tiền đường lớn tác động ra sao. Đây chính là lý do mô hình Hồi quy "
        "tuyến tính vẫn luôn được lựa chọn làm mô hình chuẩn nền (baseline) và mô hình giải thích cốt lõi trong "
        "hầu hết các nghiên cứu AVM [3], [6].",
    )

    add_h2(doc, "1.4. Các công trình nghiên cứu liên quan và so sánh các mô hình cùng lĩnh vực")
    add_body(
        doc,
        "Trong lịch sử nghiên cứu kinh tế lượng và học máy, mô hình định giá hưởng thụ (Hedonic Pricing Model) "
        "do Rosen (1974) đề xuất đã đặt nền móng cho việc biểu diễn giá bất động sản như một hàm của các thuộc tính "
        "cấu thành [11]. Sau đó, nhiều nghiên cứu thực nghiệm đã mở rộng bài toán dự đoán giá nhà bằng đa dạng "
        "nhóm thuật toán học máy từ tuyến tính đến phi tuyến [1], [6], [14]. Bảng 1.1 tổng hợp so sánh các hướng "
        "tiếp cận phổ biến cùng lĩnh vực để làm rõ vị trí và ưu điểm của phương pháp lựa chọn trong đồ án.",
    )

    add_styled_table(
        doc,
        "Bảng 1.1. So sánh các nhóm mô hình Học máy phổ biến trong dự đoán giá bất động sản",
        ["Nhóm mô hình", "Ưu điểm nổi bật", "Hạn chế chính", "Phù hợp với đồ án"],
        [
            [
                "Hồi quy tuyến tính (Linear Regression / OLS / GD)",
                "Công thức tường minh, tốc độ huấn luyện cực nhanh, giải thích trực tiếp mức đóng góp từng yếu tố (trọng số w), ít cần dữ liệu lớn.",
                "Nhạy cảm với ngoại lai và đa cộng tuyến; giả định quan hệ tuyến tính giữa đặc trưng và giá.",
                "Rất cao – Mô hình trọng tâm của Đề tài 8, kết hợp tự cài đặt NumPy & C."
            ],
            [
                "Hồi quy đa thức + Ridge / Lasso",
                "Nắm bắt được quan hệ cong phi tuyến ở bậc vừa phải; Ridge/Lasso kiểm soát Overfitting tốt và Lasso tự lọc đặc trưng.",
                "Số đặc trưng tăng nhanh theo bậc đa thức; cần tinh chỉnh siêu tham số phạt α.",
                "Rất cao – Phần mở rộng trực tiếp khắc phục hạn chế của mô hình tuyến tính."
            ],
            [
                "Cây quyết định & Random Forest",
                "Học tốt quan hệ phi tuyến và tương tác phức tạp; ít bị ảnh hưởng bởi thang đo dữ liệu.",
                "Khó ngoại suy ngoài miền dữ liệu huấn luyện; kém trực quan khi giải thích công thức giá tuyến tính.",
                "Trung bình – Thường dùng làm mô hình đối sánh ở các bài toán dữ liệu lớn hơn."
            ],
            [
                "Gradient Boosting (XGBoost, LightGBM)",
                "Độ chính xác rất cao trên dữ liệu dạng bảng lớn (hàng chục nghìn mẫu trở lên).",
                "Nhiều siêu tham số, dễ quá khớp trên tập dữ liệu nhỏ (~500 mẫu), tính 'hộp đen' cao.",
                "Thấp với phạm vi hiện tại – Gợi ý cho hướng phát triển khi dữ liệu lớn."
            ],
            [
                "Mạng nơ-ron nhân tạo (MLP / Deep Learning)",
                "Xử lý tốt dữ liệu đa phương thức (kết hợp ảnh chụp căn nhà, bản đồ vệ tinh và bảng số).",
                "Đòi hỏi lượng dữ liệu rất lớn và tài nguyên tính toán cao; khó giải thích trực tiếp.",
                "Thấp với phạm vi hiện tại – Phù hợp hướng phát triển dài hạn."
            ],
        ],
        col_widths_cm=[3.2, 4.7, 4.5, 4.1],
        font_size=10.5,
    )

    add_h2(doc, "1.5. Tóm tắt chương 1")
    add_body(
        doc,
        "Chương 1 đã phác họa bức tranh tổng quan về nhu cầu định giá bất động sản khách quan tại địa bàn "
        "Trà Vinh, chỉ ra các hạn chế về thời gian và tính chủ quan của phương pháp thủ công, đồng thời "
        "khẳng định vai trò của Học máy và mô hình Hồi quy tuyến tính trong hệ thống AVM minh bạch. "
        "Trên cơ sở so sánh các hướng tiếp cận liên quan, Chương 2 sẽ đi sâu trình bày cơ sở toán học "
        "của Hồi quy tuyến tính, thuật toán Gradient Descent, các biến thể chính quy hóa và nền tảng "
        "công nghệ Python – C/ctypes – Streamlit được áp dụng trong đồ án.",
    )

    # ==========================================================================
    # CHƯƠNG 2. CƠ SỞ LÝ THUYẾT (Bám sát 4/4 tiêu chí Rubric 3.1)
    # ==========================================================================
    add_chapter_heading(doc, "CHƯƠNG 2. CƠ SỞ LÝ THUYẾT", page_break_before=True)

    add_h2(doc, "2.1. Tổng quan về Học máy và bài toán Hồi quy có giám sát")
    add_body(
        doc,
        "Học máy (Machine Learning – ML) là một nhánh của Trí tuệ nhân tạo tập trung vào việc thiết kế "
        "các thuật toán cho phép máy tính tự học quy luật từ dữ liệu quá khứ mà không cần lập trình tường minh "
        "từng luật rẽ nhánh [4], [5]. Theo cách thức huấn luyện, Học máy thường được chia thành ba nhóm chính: "
        "Học có giám sát (Supervised Learning), Học không giám sát (Unsupervised Learning) và Học tăng cường "
        "(Reinforcement Learning).",
    )
    add_body(
        doc,
        "Trong Học có giám sát, tập dữ liệu huấn luyện bao gồm n cặp quan sát D = {(x⁽¹⁾, y⁽¹⁾), (x⁽²⁾, y⁽²⁾), ..., (x⁽ⁿ⁾, y⁽ⁿ⁾)}, "
        "trong đó x⁽ⁱ⁾ ∈ ℝᵈ là vector gồm d đặc trưng đầu vào của mẫu thứ i và y⁽ⁱ⁾ là giá trị nhãn mục tiêu tương ứng. "
        "Nếu y⁽ⁱ⁾ thuộc tập rời rạc hữu hạn (vd: có bệnh/không bệnh), bài toán thuộc nhóm Phân loại (Classification). "
        "Ngược lại, khi y⁽ⁱ⁾ là một giá trị số thực liên tục (y⁽ⁱ⁾ ∈ ℝ, như giá bán nhà đất tính theo tỷ VNĐ), "
        "bài toán được gọi là bài toán Hồi quy (Regression) [3], [4]. Mục tiêu của thuật toán hồi quy là tìm hàm "
        "xấp xỉ f(x; θ) có sai số tổng quát hóa thấp nhất trên các mẫu dữ liệu mới chưa từng xuất hiện trong tập huấn luyện.",
    )

    add_h2(doc, "2.2. Lý thuyết nghiệp vụ định giá bất động sản")
    add_body(
        doc,
        "Theo lý thuyết định giá hưởng thụ (Hedonic Pricing) trong kinh tế bất động sản [11], giá thị trường "
        "của một căn nhà là tổng hợp giá trị của hai thành phần cơ bản: (1) giá trị quyền sử dụng đất "
        "(phụ thuộc mạnh vào vị trí địa lý, mặt tiền, loại đường tiếp cận và tính pháp lý) và (2) giá trị "
        "công trình xây dựng trên đất (phụ thuộc vào diện tích sàn, số tầng, số phòng chức năng và khấu hao "
        "theo tuổi công trình). Bảng 2.1 hệ thống hóa các yếu tố nghiệp vụ cốt lõi ảnh hưởng đến giá nhà đất "
        "tại đô thị loại II như TP. Trà Vinh và các vùng lân cận.",
    )

    add_styled_table(
        doc,
        "Bảng 2.1. Tổng hợp các yếu tố nghiệp vụ chính tác động đến giá nhà đất",
        ["Nhóm yếu tố", "Thuộc tính cụ thể", "Chiều tác động dự kiến lên giá bán"],
        [
            ["Vị trí & Quy hoạch", "Phường/Xã/Huyện; khoảng cách tới trung tâm (km)", "Tác động mạnh nhất: khu vực trung tâm (Phường 1–3) có đơn giá đất cao gấp 2–3 lần khu vực ngoại ô/huyện; càng xa trung tâm giá càng giảm."],
            ["Quy mô đất", "Diện tích đất (m²); chiều rộng mặt tiền (m)", "Tương quan thuận mạnh: diện tích lớn và mặt tiền rộng thuận lợi kinh doanh/thiết kế kiến trúc nên đẩy giá tăng rõ rệt."],
            ["Hạ tầng giao thông", "Mặt tiền đường lớn, đường nhựa nội bộ, hẻm xe hơi, hẻm xe máy", "Khả năng tiếp cận giao thông quyết định tính thanh khoản và giá trị thương mại; nhà mặt tiền đường lớn có giá vượt trội so với hẻm nhỏ."],
            ["Kết cấu công trình", "Số tầng, số phòng ngủ, số phòng vệ sinh, năm xây dựng", "Phản ánh chi phí xây dựng và mức độ tiện nghi; nhà nhiều tầng, xây mới có giá trị cao hơn nhà cũ xuống cấp."],
            ["Tình trạng pháp lý", "Sổ hồng riêng, sổ đỏ thổ cư, giấy tờ hợp lệ", "Pháp lý minh bạch (sổ hồng riêng) giảm rủi ro giao dịch và hỗ trợ vay ngân hàng nên được định giá cao hơn."],
        ],
        col_widths_cm=[3.2, 5.0, 8.3],
        font_size=11.0,
    )

    add_h2(doc, "2.3. Cơ sở toán học của Hồi quy tuyến tính (Linear Regression)")

    add_h3(doc, "2.3.1. Mô hình hồi quy tuyến tính đa biến")
    add_body(
        doc,
        "Cho một căn nhà được biểu diễn bởi vector đặc trưng x = [x₁, x₂, ..., x_d]ᵀ ∈ ℝᵈ. Mô hình hồi quy "
        "tuyến tính đa biến ước lượng giá bán ŷ thông qua tổ hợp tuyến tính của các đặc trưng và hệ số chặn:",
    )
    add_formula(doc, "ŷ = w₁x₁ + w₂x₂ + ... + w_d x_d + b = wᵀx + b", "2.1")
    add_body(
        doc,
        "Trong đó w = [w₁, w₂, ..., w_d]ᵀ ∈ ℝᵈ là vector trọng số (hệ số hồi quy) biểu thị mức độ đóng góp "
        "của từng đặc trưng và b ∈ ℝ là hệ số chặn (bias/intercept). Với toàn bộ tập huấn luyện gồm n mẫu "
        "được xếp thành ma trận thiết kế X ∈ ℝⁿˣᵈ và vector mục tiêu y ∈ ℝⁿ, phương trình dự đoán được viết "
        "gọn dưới dạng ma trận:",
    )
    add_formula(doc, "ŷ = Xw + b·1ₙ", "2.2")
    add_body(
        doc,
        "Dạng biểu diễn ma trận (2.2) là cơ sở trực tiếp để triển khai tính toán vector hóa trong NumPy "
        "cũng như duyệt hàng liên tiếp (row-major) trong ngôn ngữ C.",
    )

    add_h3(doc, "2.3.2. Hàm mất mát MSE và nghiệm giải tích OLS (SVD)")
    add_body(
        doc,
        "Để tìm bộ tham số tối ưu (w*, b*), phương pháp Bình phương tối thiểu (Ordinary Least Squares – OLS) "
        "cực tiểu hóa hàm mất mát Sai số bình phương trung bình (Mean Squared Error – MSE) trên tập huấn luyện:",
    )
    add_formula(doc, "L(w, b) = (1 / n) · Σᵢ₌₁ⁿ (ŷᵢ − yᵢ)² = (1 / n) · ‖Xw + b·1ₙ − y‖₂²", "2.3")
    add_body(
        doc,
        "Vì L(w, b) là một hàm bậc hai lồi chặt (khi ma trận thiết kế mở rộng X̃ = [X, 1ₙ] có hạng cột đầy đủ), "
        "nó tồn tại duy nhất một điểm cực tiểu toàn cục. Đặt đạo hàm của hàm mất mát theo vector tham số mở rộng "
        "θ = [wᵀ, b]ᵀ bằng 0, ta thu được phương trình chuẩn tắc (Normal Equation) [3]:",
    )
    add_formula(doc, "θ* = (X̃ᵀ X̃)⁻¹ X̃ᵀ y", "2.4")
    add_body(
        doc,
        "Trong thực tế cài đặt phần mềm, việc nghịch đảo trực tiếp ma trận (X̃ᵀ X̃) có thể kém ổn định số học "
        "khi các đặc trưng có hiện tượng đa cộng tuyến gần (ma trận suy biến). Do đó, lớp LinearRegression của "
        "thư viện scikit-learn sử dụng phân rã giá trị kỳ dị SVD (Singular Value Decomposition) thông qua thư viện "
        "LAPACK để tính giả nghịch đảo Moore–Penrose X̃⁺y với độ chính xác và độ ổn định số học cao [9]. "
        "Tuy nhiên, phương pháp giải tích có độ phức tạp O(n·d² + d³), trở nên tốn kém bộ nhớ khi số lượng "
        "đặc trưng d hoặc số mẫu n rất lớn.",
    )

    add_h3(doc, "2.3.3. Thuật toán tối ưu hóa Batch Gradient Descent")
    add_body(
        doc,
        "Khác với nghiệm giải tích, thuật toán Hạ gradient (Batch Gradient Descent – GD) tìm điểm cực tiểu "
        "của hàm mất mát L(w, b) một cách lặp dần bằng cách di chuyển theo hướng ngược với vector đạo hàm riêng "
        "(gradient) tại vị trí hiện tại [4]. Từ công thức (2.3), đạo hàm riêng của hàm mất mát MSE theo vector "
        "trọng số w và hệ số chặn b được xác định như sau:",
    )
    add_formula(doc, "∇_w L(w, b) = (2 / n) · Xᵀ (Xw + b·1ₙ − y)", "2.5")
    add_formula(doc, "∂L(w, b) / ∂b = (2 / n) · Σᵢ₌₁ⁿ (ŷᵢ − yᵢ)", "2.6")
    add_body(
        doc,
        "Tại mỗi vòng lặp t = 0, 1, ..., T−1, tham số mô hình được cập nhật đồng thời với tốc độ học "
        "(learning rate) α > 0:",
    )
    add_formula(doc, "w⁽ᵗ⁺¹⁾ = w⁽ᵗ⁾ − α · ∇_w L(w⁽ᵗ⁾, b⁽ᵗ⁾) ;   b⁽ᵗ⁺¹⁾ = b⁽ᵗ⁾ − α · ∂L(w⁽ᵗ⁾, b⁽ᵗ⁾)/∂b", "2.7")
    add_body(
        doc,
        "Tốc độ học α đóng vai trò quyết định đến sự thành công của quá trình hội tụ: nếu α quá nhỏ, hàm mất mát "
        "giảm rất chậm và đòi hỏi số vòng lặp lớn mới đạt gần nghiệm tối ưu; ngược lại, nếu α vượt quá ngưỡng "
        "giới hạn ổn định 2 / λ_max(H) (với λ_max(H) là trị riêng lớn nhất của ma trận Hessian H = (2/n)X̃ᵀX̃), "
        "các bước nhảy sẽ vượt qua đáy cực tiểu và dao động biên độ tăng dần theo hàm mũ dẫn đến hiện tượng "
        "phân kỳ (tràn số NaN/Inf) [3], [4].",
    )

    add_h3(doc, "2.3.4. Tác động của chuẩn hóa dữ liệu lên hình học hàm mất mát")
    add_body(
        doc,
        "Khi các đặc trưng đầu vào có thang đo chênh lệch lớn (ví dụ trong bài toán nhà đất, biến năm xây dựng "
        "nằm quanh mốc 2.020, diện tích quanh mốc 130, trong khi các biến One-Hot vị trí chỉ mang giá trị 0 hoặc 1), "
        "chỉ số điều kiện (condition number κ = λ_max / λ_min) của ma trận Hessian trở nên cực lớn. Về mặt hình học, "
        "các đường đồng mức của hàm mất mát bị kéo dẹt thành hình elip rất hẹp, khiến gradient gần như vuông góc với "
        "hướng về tâm cực tiểu và dễ gây bùng nổ giá trị chỉ sau vài vòng lặp. Chuẩn hóa dữ liệu đưa các đặc trưng "
        "về cùng bậc độ lớn giúp đường đồng mức trở nên gần tròn, từ đó cho phép chọn tốc độ học lớn hơn và hội tụ "
        "nhanh chóng. Bảng 2.2 tóm tắt các phương pháp chuẩn hóa được thực nghiệm trong đồ án.",
    )

    add_styled_table(
        doc,
        "Bảng 2.2. So sánh ba phương pháp chuẩn hóa dữ liệu phổ biến",
        ["Phương pháp", "Công thức biến đổi", "Đặc điểm & Phạm vi áp dụng"],
        [
            ["Không chuẩn hóa (Raw)", "x' = x", "Giữ nguyên đơn vị gốc; nghiệm OLS không đổi nhưng Gradient Descent rất dễ phân kỳ khi biên độ các cột chênh lệch."],
            ["MinMaxScaler", "x' = (x − x_min) / (x_max − x_min)", "Đưa mọi đặc trưng về đoạn [0, 1]; bảo toàn khoảng cách tương đối nhưng nhạy cảm nếu còn điểm ngoại lai cực lớn."],
            ["StandardScaler (Z-score)", "x' = (x − μ) / σ", "Đưa dữ liệu về trung bình 0 và độ lệch chuẩn 1; lý tưởng nhất cho Gradient Descent, Ridge và Lasso."],
        ],
        col_widths_cm=[3.8, 5.2, 7.5],
        font_size=11.0,
    )

    add_h2(doc, "2.4. Hồi quy đa thức, hiện tượng Overfitting và Chính quy hóa")

    add_h3(doc, "2.4.1. Đánh đổi Bias – Variance (Underfitting và Overfitting)")
    add_body(
        doc,
        "Sai số dự đoán kỳ vọng của một mô hình học máy trên dữ liệu mới có thể được phân rã thành ba thành phần: "
        "Sai lệch bình phương (Bias²), Phương sai (Variance) và Nhiễu không thể khử (Irreducible Error) [3]. "
        "Mô hình quá đơn giản (Bias cao, Variance thấp) dẫn đến hiện tượng Chưa khớp (Underfitting) — sai số cao "
        "trên cả tập Train và tập Test. Ngược lại, khi tăng độ phức tạp mô hình quá mức (Bias thấp, Variance cao), "
        "mô hình học thuộc cả nhiễu ngẫu nhiên trong tập huấn luyện, dẫn đến hiện tượng Quá khớp (Overfitting): "
        "sai số Train tiến gần về 0 nhưng sai số trên tập Test tăng vọt đột biến.",
    )

    add_h3(doc, "2.4.2. Hồi quy đa thức (Polynomial Regression)")
    add_body(
        doc,
        "Hồi quy đa thức bậc p mở rộng không gian đặc trưng ban đầu bằng cách bổ sung toàn bộ các số hạng lũy thừa "
        "và tích tương tác có tổng bậc không vượt quá p (ví dụ với 2 biến x₁, x₂ ở bậc 2 sẽ sinh ra [x₁, x₂, x₁², x₁x₂, x₂²]). "
        "Với d đặc trưng số ban đầu, số đặc trưng sinh ra ở bậc p là C(d + p, p) − 1 — tăng rất nhanh theo hàm tổ hợp "
        "(với d = 7, bậc 1 có 7 đặc trưng nhưng lên bậc 4 đã bùng nổ thành 329 đặc trưng, tiệm cận số mẫu huấn luyện 380). "
        "Đây là môi trường điển hình phát sinh hiện tượng Overfitting nếu không có cơ chế ràng buộc độ lớn trọng số.",
    )

    add_h3(doc, "2.4.3. Chính quy hóa Ridge (L2) và Lasso (L1)")
    add_body(
        doc,
        "Chính quy hóa (Regularization) khắc phục Overfitting bằng cách bổ sung một số hạng phạt độ lớn vector "
        "trọng số w vào hàm mất mát MSE (không phạt hệ số chặn b), được điều chỉnh bởi siêu tham số α ≥ 0 [6], [13]:",
    )
    add_formula(doc, "L_Ridge(w, b) = (1 / n) · ‖Xw + b·1ₙ − y‖₂² + α · ‖w‖₂²", "2.8")
    add_formula(doc, "L_Lasso(w, b) = (1 / n) · ‖Xw + b·1ₙ − y‖₂² + α · ‖w‖₁", "2.9")
    add_body(
        doc,
        "Sự khác biệt hình học giữa miền ràng buộc hình cầu chuẩn L2 của Ridge và hình thoi có đỉnh nhọn trên "
        "các trục tọa độ chuẩn L1 của Lasso tạo nên hai đặc tính bổ trợ nhau (Bảng 2.3): Ridge co nhỏ đồng đều "
        "các trọng số (giúp ổn định ma trận khi có đa cộng tuyến mạnh), trong khi Lasso có xu hướng đưa chính xác "
        "nhiều trọng số kém quan trọng về 0 (tính thưa – Sparsity), qua đó thực hiện luôn nhiệm vụ chọn lọc đặc trưng.",
    )

    add_styled_table(
        doc,
        "Bảng 2.3. So sánh đặc tính giữa Hồi quy tuyến tính thường, Ridge (L2) và Lasso (L1)",
        ["Tiêu chí", "OLS (Không phạt)", "Ridge (Phạt L2)", "Lasso (Phạt L1)"],
        [
            ["Số hạng phạt", "Không có", "α · Σ w_j²", "α · Σ |w_j|"],
            ["Nghiệm đóng", "Có (nếu X̃ᵀX̃ khả nghịch)", "Luôn có: (XᵀX + αI)⁻¹Xᵀy", "Không có nghiệm đóng; giải bằng Coordinate Descent"],
            ["Chọn lọc đặc trưng", "Không", "Không (co gần 0 nhưng hiếm khi bằng 0)", "Có (tạo mô hình thưa – nhiều w_j = 0)"],
            ["Khả năng chống Overfitting", "Kém ở bậc đa thức cao", "Rất tốt, ổn định khi nhiều biến tương quan", "Tốt, giúp loại bỏ đặc trưng nhiễu"],
        ],
        col_widths_cm=[3.6, 3.8, 4.5, 4.6],
        font_size=10.8,
    )

    add_h2(doc, "2.5. Quy trình tiền xử lý dữ liệu và các chỉ số đánh giá mô hình")

    add_h3(doc, "2.5.1. Tiền xử lý dữ liệu và phòng tránh Data Leakage")
    add_body(
        doc,
        "Chất lượng mô hình hồi quy phụ thuộc trực tiếp vào chất lượng dữ liệu đầu vào. Quy trình tiền xử lý "
        "chuẩn trong đồ án giải quyết bốn vấn đề cốt lõi: (1) điền khuyết giá trị thiếu bằng trung vị (median) "
        "cho biến số và mode cho biến phân loại; (2) nhận diện và loại bỏ điểm ngoại lai vượt ngưỡng 1,5 × IQR "
        "để tránh làm méo đường hồi quy; (3) mã hóa biến phân loại sang dạng số bằng One-Hot Encoding với "
        "drop_first = True nhằm tránh đa cộng tuyến hoàn hảo (Dummy Variable Trap); và (4) tuân thủ nghiêm ngặt "
        "nguyên tắc chống rò rỉ dữ liệu (Data Leakage): chỉ tính tham số chuẩn hóa (μ, σ hoặc min, max) trên tập "
        "huấn luyện (Train), sau đó áp dụng tham số đó để biến đổi tập kiểm thử (Test) và mẫu dự đoán mới.",
    )

    add_h3(doc, "2.5.2. Hệ thống chỉ số đánh giá mô hình hồi quy")
    add_body(
        doc,
        "Để đánh giá khách quan chất lượng dự đoán giá nhà từ nhiều góc nhìn (sai số trung bình, mức độ nhạy với "
        "sai số lớn, tỷ lệ phần trăm và khả năng giải thích phương sai), đồ án sử dụng đồng thời bốn chỉ số chuẩn "
        "được trình bày trong Bảng 2.4.",
    )

    add_styled_table(
        doc,
        "Bảng 2.4. Tổng hợp các chỉ số đánh giá mô hình hồi quy và ý nghĩa thực tiễn",
        ["Chỉ số", "Công thức toán học", "Đơn vị", "Ý nghĩa đánh giá"],
        [
            ["MAE", "(1/n) · Σ |yᵢ − ŷᵢ|", "Tỷ VNĐ", "Sai số tuyệt đối trung bình; trực quan và ít bị chi phối bởi vài điểm lệch lớn."],
            ["RMSE", "√[(1/n) · Σ (yᵢ − ŷᵢ)²]", "Tỷ VNĐ", "Phạt nặng các dự đoán sai lệch lớn; luôn thỏa mãn RMSE ≥ MAE."],
            ["R²", "1 − [Σ(yᵢ − ŷᵢ)² / Σ(yᵢ − ȳ)²]", "Không thứ nguyên", "Tỷ lệ phương sai giá nhà được mô hình giải thích; càng gần 1 càng tốt."],
            ["MAPE", "(100%/n) · Σ |(yᵢ − ŷᵢ) / yᵢ|", "%", "Sai số tương đối trung bình theo phần trăm giá trị thực tế."],
        ],
        col_widths_cm=[2.2, 5.2, 2.5, 6.6],
        font_size=10.8,
    )

    add_h2(doc, "2.6. Các công nghệ, ngôn ngữ và công cụ sử dụng")

    add_h3(doc, "2.6.1. Ngôn ngữ Python và hệ sinh thái Khoa học dữ liệu")
    add_body(
        doc,
        "Python (ra mắt năm 1991 bởi Guido van Rossum) hiện là ngôn ngữ lập trình dẫn đầu trong lĩnh vực "
        "Khoa học dữ liệu và Trí tuệ nhân tạo nhờ cú pháp sáng sủa và hệ sinh thái thư viện tính toán mạnh mẽ. "
        "Trong đồ án này, Python 3.12 được kết hợp cùng các thư viện cốt lõi: NumPy (ra đời năm 2006, cung cấp "
        "cấu trúc ndarray và đại số tuyến tính vector hóa cho thuật toán Gradient Descent tự cài đặt) [5], "
        "Pandas (xử lý dữ liệu dạng bảng DataFrame phục vụ EDA và tiền xử lý) [8], scikit-learn (ra mắt năm 2007, "
        "cung cấp LinearRegression, PolynomialFeatures, Ridge, Lasso để đối chiếu và mở rộng) [9], "
        "cùng Plotly và Matplotlib/Seaborn phục vụ trực quan hóa tương tác và xuất đồ thị chất lượng cao.",
    )

    add_h3(doc, "2.6.2. Ngôn ngữ C, thư viện động và cơ chế giao tiếp ctypes (FFI)")
    add_body(
        doc,
        "Mặc dù Python rất linh hoạt cho phát triển nhanh, bản chất thông dịch (interpreted) khiến các vòng lặp "
        "thuần trong Python phát sinh chi phí quản lý kiểu động và gọi hàm lặp lại đáng kể. Ngôn ngữ C "
        "(do Dennis Ritchie phát triển tại Bell Labs từ năm 1972) là ngôn ngữ biên dịch thẳng xuống mã máy, "
        "cho phép kiểm soát trực tiếp con trỏ bộ nhớ và tối ưu truy cập bộ nhớ đệm CPU (cache locality) thông qua "
        "các cờ tối ưu hóa trình biên dịch (/O2 trên MSVC, -O3 trên GCC/Clang) [7].",
    )
    add_body(
        doc,
        "Thư viện chuẩn ctypes tích hợp sẵn trong Python cung cấp giao diện FFI (Foreign Function Interface) "
        "cho phép nạp trực tiếp thư viện liên kết động (.dll trên Windows, .so trên Linux) và gọi hàm C mà "
        "không cần biên dịch C-Extension phụ thuộc phiên bản Python [10]. Đặc biệt, bằng cách đảm bảo mảng NumPy "
        "nằm trên vùng nhớ liên tiếp hàng (np.ascontiguousarray với kiểu float64), Python có thể truyền thẳng "
        "con trỏ địa chỉ bộ nhớ (zero-copy pointer passing) sang hàm C gd_fit(...) để thực thi toàn bộ hàng nghìn "
        "vòng lặp Gradient Descent ở tốc độ mã máy bản địa.",
    )

    add_h3(doc, "2.6.3. Framework giao diện web Streamlit và đóng gói Docker")
    add_body(
        doc,
        "Để trình diễn mô hình học máy tới người dùng cuối một cách trực quan, đồ án lựa chọn Streamlit "
        "(ra mắt năm 2019) — framework mã nguồn mở chuyên dụng cho ứng dụng dữ liệu bằng Python thuần [12]. "
        "Bảng 2.5 so sánh Streamlit với các lựa chọn phổ biến khác để lý giải quyết định công nghệ của đồ án. "
        "Ngoài ra, hệ thống còn tích hợp cấu hình Docker (Dockerfile và docker-compose.yml) giúp tái lập môi trường "
        "Python + trình biên dịch GCC đồng nhất trên mọi máy chủ.",
    )

    add_styled_table(
        doc,
        "Bảng 2.5. So sánh các framework xây dựng ứng dụng minh họa Học máy bằng Python",
        ["Tiêu chí", "Streamlit (Lựa chọn)", "Gradio", "Flask / FastAPI + React"],
        [
            ["Tốc độ xây dựng giao diện", "Rất nhanh, viết 100% bằng Python, hỗ trợ đa tab, sidebar, form, KPI card.", "Rất nhanh nhưng chủ yếu tối ưu cho demo 1 input → 1 output.", "Chậm hơn nhiều do phải phát triển tách biệt Frontend và Backend API."],
            ["Tích hợp biểu đồ tương tác", "Hỗ trợ bản địa Plotly, Matplotlib, bảng DataFrame lọc/sắp xếp.", "Hỗ trợ ở mức cơ bản.", "Linh hoạt tối đa nhưng cần viết nhiều mã JavaScript/TypeScript."],
            ["Phù hợp báo cáo đồ án ML", "Xuất sắc: dễ trình bày toàn bộ quy trình EDA → Train → Eval → Demo.", "Tốt cho demo suy luận nhanh.", "Phù hợp hệ thống thương mại quy mô lớn."],
        ],
        col_widths_cm=[3.4, 4.8, 4.1, 4.2],
        font_size=10.5,
    )

    add_h2(doc, "2.7. Tóm tắt chương 2")
    add_body(
        doc,
        "Chương 2 đã hệ thống hóa đầy đủ nền tảng lý thuyết phục vụ đồ án, từ nghiệp vụ định giá bất động sản, "
        "cơ sở toán học của Hồi quy tuyến tính (OLS và Batch Gradient Descent), tác động của chuẩn hóa dữ liệu, "
        "đánh đổi Bias–Variance với Hồi quy đa thức – Ridge/Lasso, cho đến kiến trúc kết hợp Python – C/ctypes "
        "và Streamlit. Chương 3 sẽ trình bày chi tiết quá trình phân tích, thiết kế và hiện thực hóa các thành phần "
        "này thành phần mềm hoàn chỉnh.",
    )
