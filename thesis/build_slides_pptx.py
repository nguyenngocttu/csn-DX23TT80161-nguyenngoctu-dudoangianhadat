"""
Tạo bộ Slide thuyết trình PowerPoint (.pptx) chuẩn 16:9 phục vụ bảo vệ
Thực tập Đồ án Chuyên ngành – Khoa CNTT – Trường Kỹ thuật và Công nghệ – ĐH Trà Vinh.

Tuân thủ chặt chẽ tiêu chí chấm Slide trên Phiếu đánh giá TVU (Mục 4):
- Bố cục chuyên nghiệp 16:9, sạch sẽ, không quá 3 màu chữ trên mỗi slide:
    + Xanh đậm TVU (#083A8C) cho tiêu đề & nhấn mạnh
    + Xám than đậm (#1E293B) cho nội dung chính
    + Xanh ngọc (#0F766E) cho KPI / điểm nổi bật (slide bìa & kết dùng trắng trên nền xanh)
- Đa dạng hình thức: thẻ KPI, bảng biểu, sơ đồ kiến trúc, biểu đồ 300 DPI thực tế
- Nội dung ngắn gọn, súc tích, dễ đọc từ xa; kèm ghi chú thuyết trình (Speaker Notes) từng slide

Đầu ra:
  thesis/abs/Slide_Bao_cao_Do_an_Du_doan_gia_nha_dat.pptx
"""

import json
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

REPO_ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = REPO_ROOT / "scr" / "figures"
OUT_PATH = REPO_ROOT / "thesis" / "abs" / "Slide_Bao_cao_Do_an_Du_doan_gia_nha_dat.pptx"

GITHUB_URL = "https://github.com/nguyenngocttu/csn-DX23TT80161-nguyenngoctu-dudoangianhadat.git"

# Bảng màu đồng nhất (tối đa 3 màu chữ trên mỗi slide nội dung!)
NAVY = RGBColor(8, 58, 140)       # Màu chữ 1: Xanh TVU (tiêu đề, nhấn mạnh)
CHARCOAL = RGBColor(30, 41, 59)   # Màu chữ 2: Xám than đậm (nội dung)
TEAL = RGBColor(15, 118, 110)     # Màu chữ 3: Xanh ngọc (KPI / kết quả nổi bật)
WHITE = RGBColor(255, 255, 255)   # Dùng trên nền xanh đậm (bìa, cảm ơn, header bảng)
ICE_BG = RGBColor(241, 245, 249)  # Nền thẻ nhẹ
SOFT_BLUE = RGBColor(219, 234, 254)
SOFT_TEAL = RGBColor(204, 251, 241)
BORDER_GRAY = RGBColor(203, 213, 225)
LIGHT_BG = RGBColor(248, 250, 252)

FONT_MAIN = "Segoe UI"


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def add_header_footer(slide, title: str, subtitle: str, page_num: int, total_pages: int = 15) -> None:
    """Thanh tiêu đề trên cùng và chân trang đồng bộ cho mọi slide nội dung."""
    set_slide_bg(slide, WHITE)

    # Dải màu nhấn mảnh trên cùng
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = NAVY
    top_bar.line.fill.background()

    # Tiêu đề chính
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(11.6), Inches(0.52))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_MAIN
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY

    # Phụ đề ngắn
    if subtitle:
        tb_sub = slide.shapes.add_textbox(Inches(0.55), Inches(0.73), Inches(11.6), Inches(0.32))
        tf_s = tb_sub.text_frame
        tf_s.margin_left = tf_s.margin_right = tf_s.margin_top = tf_s.margin_bottom = 0
        ps = tf_s.paragraphs[0]
        rs = ps.add_run()
        rs.text = subtitle
        rs.font.name = FONT_MAIN
        rs.font.size = Pt(12.5)
        rs.font.color.rgb = TEAL

    # Đường kẻ phân cách header
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.08), Inches(12.23), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER_GRAY
    line.line.fill.background()

    # Chân trang mảnh
    f_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.04), Inches(12.23), Inches(0.015))
    f_line.fill.solid()
    f_line.fill.fore_color.rgb = BORDER_GRAY
    f_line.line.fill.background()

    tb_fl = slide.shapes.add_textbox(Inches(0.55), Inches(7.10), Inches(9.5), Inches(0.3))
    pf = tb_fl.text_frame.paragraphs[0]
    rf = pf.add_run()
    rf.text = "Đề tài 8: Hồi quy tuyến tính dự đoán giá nhà đất  |  Khoa CNTT – Trường KT&CN – ĐH Trà Vinh"
    rf.font.name = FONT_MAIN
    rf.font.size = Pt(10)
    rf.font.color.rgb = CHARCOAL

    tb_fr = slide.shapes.add_textbox(Inches(11.4), Inches(7.10), Inches(1.38), Inches(0.3))
    pfr = tb_fr.text_frame.paragraphs[0]
    pfr.alignment = PP_ALIGN.RIGHT
    rfr = pfr.add_run()
    rfr.text = f"{page_num} / {total_pages}"
    rfr.font.name = FONT_MAIN
    rfr.font.size = Pt(10.5)
    rfr.font.bold = True
    rfr.font.color.rgb = NAVY


def add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    """Chèn ảnh giữ đúng tỷ lệ gốc (không bao giờ méo hình), căn giữa khung cho trước."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio >= box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: Sequence[Tuple[str, str]],
    bg_color: RGBColor = LIGHT_BG,
    title_color: RGBColor = NAVY,
    font_size: float = 14.0,
) -> None:
    """Tạo thẻ nội dung bo góc gọn gàng với tiêu đề và danh sách gạch đầu dòng ngắn."""
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = BORDER_GRAY
    shape.line.width = Pt(1.0)

    tb = slide.shapes.add_textbox(
        Inches(left + 0.18), Inches(top + 0.12), Inches(width - 0.36), Inches(height - 0.22)
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(8)
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = FONT_MAIN
    r0.font.size = Pt(font_size + 2.0)
    r0.font.bold = True
    r0.font.color.rgb = title_color

    for lead, body in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(6)
        p.line_spacing = 1.18
        rb = p.add_run()
        rb.text = "• "
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(font_size)
        rb.font.bold = True
        rb.font.color.rgb = TEAL

        if lead:
            rl = p.add_run()
            rl.text = lead
            rl.font.name = FONT_MAIN
            rl.font.size = Pt(font_size)
            rl.font.bold = True
            rl.font.color.rgb = NAVY

        rt = p.add_run()
        rt.text = body
        rt.font.name = FONT_MAIN
        rt.font.size = Pt(font_size)
        rt.font.color.rgb = CHARCOAL


def add_kpi_box(
    slide, left: float, top: float, width: float, height: float, label: str, value: str, note: str
) -> None:
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.adjustments[0] = 0.08
    shape.fill.solid()
    shape.fill.fore_color.rgb = LIGHT_BG
    shape.line.color.rgb = NAVY
    shape.line.width = Pt(1.2)

    tb = slide.shapes.add_textbox(Inches(left + 0.10), Inches(top + 0.10), Inches(width - 0.20), Inches(height - 0.16))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = label
    r1.font.name = FONT_MAIN
    r1.font.size = Pt(11.5)
    r1.font.bold = True
    r1.font.color.rgb = CHARCOAL

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = value
    r2.font.name = FONT_MAIN
    r2.font.size = Pt(22)
    r2.font.bold = True
    r2.font.color.rgb = TEAL

    p3 = tf.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(2)
    r3 = p3.add_run()
    r3.text = note
    r3.font.name = FONT_MAIN
    r3.font.size = Pt(10.5)
    r3.font.color.rgb = NAVY


def add_clean_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Optional[Sequence[float]] = None,
    font_size: float = 11.5,
) -> None:
    tbl_shape = slide.shapes.add_table(
        1 + len(rows), len(headers), Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tbl = tbl_shape.table
    if col_widths:
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(cw)

    # Header
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(h)
        r.font.name = FONT_MAIN
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    # Rows
    for i, rvals in enumerate(rows):
        bg = LIGHT_BG if i % 2 == 1 else WHITE
        for j, val in enumerate(rvals):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.bold = (j == 0)
            r.font.color.rgb = NAVY if j == 0 else CHARCOAL


def build_presentation() -> Path:
    stats = json.loads((FIG_DIR / "experiment_stats.json").read_text(encoding="utf-8"))
    eda = stats["eda"]
    m_np = stats["models_linear"]["numpy_gd"]
    m_c = stats["models_linear"]["c_gd"]
    m_sk = stats["models_linear"]["sklearn_lr"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]
    total = 17

    # ==========================================================================
    # SLIDE 1: TRANG BÌA (Nền xanh đậm TVU sang trọng, 2 màu chữ: trắng + xanh nhạt)
    # ==========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, NAVY)

    # Khối trang trí bên phải nền trắng dịu để đặt Logo TVU nổi bật
    right_panel = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.2), Inches(0), Inches(4.133), Inches(7.5))
    right_panel.fill.solid()
    right_panel.fill.fore_color.rgb = LIGHT_BG
    right_panel.line.fill.background()

    accent_strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(9.12), Inches(0), Inches(0.08), Inches(7.5))
    accent_strip.fill.solid()
    accent_strip.fill.fore_color.rgb = TEAL
    accent_strip.line.fill.background()

    add_picture_fit(s1, FIG_DIR / "tvu_logo.png", 9.65, 1.45, 3.2, 3.2)

    tb_iso = s1.shapes.add_textbox(Inches(9.4), Inches(4.80), Inches(3.7), Inches(1.2))
    tf_iso = tb_iso.text_frame
    tf_iso.word_wrap = True
    p_iso1 = tf_iso.paragraphs[0]
    p_iso1.alignment = PP_ALIGN.CENTER
    r_iso1 = p_iso1.add_run()
    r_iso1.text = "TRƯỜNG ĐẠI HỌC TRÀ VINH\nTRƯỜNG KỸ THUẬT VÀ CÔNG NGHỆ\nKHOA CÔNG NGHỆ THÔNG TIN"
    r_iso1.font.name = FONT_MAIN
    r_iso1.font.size = Pt(12.5)
    r_iso1.font.bold = True
    r_iso1.font.color.rgb = NAVY

    p_iso2 = tf_iso.add_paragraph()
    p_iso2.alignment = PP_ALIGN.CENTER
    p_iso2.space_before = Pt(10)
    r_iso2 = p_iso2.add_run()
    r_iso2.text = "ISO 9001:2015  •  Vĩnh Long, 2026"
    r_iso2.font.name = FONT_MAIN
    r_iso2.font.size = Pt(11)
    r_iso2.font.color.rgb = TEAL

    # Nội dung bìa bên trái
    tb_b = s1.shapes.add_textbox(Inches(0.75), Inches(0.90), Inches(8.0), Inches(5.9))
    tf_b = tb_b.text_frame
    tf_b.word_wrap = True

    p_tag = tf_b.paragraphs[0]
    r_tag = p_tag.add_run()
    r_tag.text = "BÁO CÁO THỰC TẬP ĐỒ ÁN CHUYÊN NGÀNH"
    r_tag.font.name = FONT_MAIN
    r_tag.font.size = Pt(15)
    r_tag.font.bold = True
    r_tag.font.color.rgb = SOFT_TEAL

    p_title = tf_b.add_paragraph()
    p_title.space_before = Pt(18)
    r_title = p_title.add_run()
    r_title.text = "HỒI QUY TUYẾN TÍNH\nDỰ ĐOÁN GIÁ NHÀ ĐẤT"
    r_title.font.name = FONT_MAIN
    r_title.font.size = Pt(36)
    r_title.font.bold = True
    r_title.font.color.rgb = WHITE

    p_sub = tf_b.add_paragraph()
    p_sub.space_before = Pt(14)
    r_sub = p_sub.add_run()
    r_sub.text = "Dữ liệu nhà đất Trà Vinh  •  Gradient Descent (NumPy & C/ctypes)\nHồi quy đa thức, Ridge/Lasso  •  Ứng dụng Demo Streamlit"
    r_sub.font.name = FONT_MAIN
    r_sub.font.size = Pt(15)
    r_sub.font.color.rgb = SOFT_BLUE

    p_info = tf_b.add_paragraph()
    p_info.space_before = Pt(42)
    p_info.line_spacing = 1.45
    r_info = p_info.add_run()
    r_info.text = (
        "Sinh viên thực hiện:  [Họ và tên sinh viên]\n"
        "MSSV / Lớp:             170123617  –  DX23TT80161\n"
        "Giảng viên hướng dẫn:  ThS. Nguyễn Nhứt Lam"
    )
    r_info.font.name = FONT_MAIN
    r_info.font.size = Pt(15.5)
    r_info.font.color.rgb = WHITE

    add_notes(
        s1,
        "Kính chào quý thầy cô trong Hội đồng chấm Thực tập Đồ án Chuyên ngành. "
        "Em là [Họ và tên], sinh viên lớp DX23TT80161. Hôm nay em xin trình bày báo cáo Đề tài số 8: "
        "'Hồi quy tuyến tính dự đoán giá nhà đất' dưới sự hướng dẫn của thầy ThS. Nguyễn Nhứt Lam."
    )

    # ==========================================================================
    # SLIDE 2: NỘI DUNG TRÌNH BÀY (AGENDA)
    # ==========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_header_footer(s2, "NỘI DUNG TRÌNH BÀY", "Lộ trình 6 phần trọng tâm của bài báo cáo", 2, total)

    agenda_items = [
        ("01", "Đặt vấn đề & Mục tiêu", "Bối cảnh định giá nhà đất Trà Vinh và 5 mục tiêu cụ thể của đề tài."),
        ("02", "Cơ sở lý thuyết", "Hồi quy tuyến tính, Gradient Descent, Overfitting và Ridge / Lasso."),
        ("03", "Dữ liệu & Kiến trúc hệ thống", "Bộ dữ liệu Trà Vinh, pipeline chống Data Leakage và kiến trúc 4 tầng."),
        ("04", "Kết quả thực nghiệm", "EDA, hội tụ GD, đối chiếu scikit-learn, Đa thức/Ridge/Lasso & Benchmark C."),
        ("05", "Demo ứng dụng Streamlit", "Trình diễn giao diện 6 tab và kịch bản dự đoán nhà đất kèm giải thích."),
        ("06", "Kết luận & Hướng phát triển", "Tổng kết kết quả, nhìn nhận hạn chế và đề xuất mở rộng tương lai."),
    ]
    for idx, (num, head, desc) in enumerate(agenda_items):
        col = idx % 2
        row = idx // 2
        lx = 0.65 + col * 6.2
        ty = 1.45 + row * 1.78
        box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx), Inches(ty), Inches(5.85), Inches(1.48))
        box.adjustments[0] = 0.08
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = BORDER_GRAY

        badge = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx + 0.18), Inches(ty + 0.34), Inches(0.85), Inches(0.80))
        badge.adjustments[0] = 0.15
        badge.fill.solid()
        badge.fill.fore_color.rgb = NAVY
        badge.line.fill.background()
        pb = badge.text_frame.paragraphs[0]
        pb.alignment = PP_ALIGN.CENTER
        rb = pb.add_run()
        rb.text = num
        rb.font.name = FONT_MAIN
        rb.font.size = Pt(20)
        rb.font.bold = True
        rb.font.color.rgb = WHITE

        tb = s2.shapes.add_textbox(Inches(lx + 1.20), Inches(ty + 0.18), Inches(4.45), Inches(1.15))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run()
        r1.text = head
        r1.font.name = FONT_MAIN
        r1.font.size = Pt(17)
        r1.font.bold = True
        r1.font.color.rgb = NAVY

        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        r2 = p2.add_run()
        r2.text = desc
        r2.font.name = FONT_MAIN
        r2.font.size = Pt(13)
        r2.font.color.rgb = CHARCOAL

    add_notes(
        s2,
        "Bài trình bày của em gồm 6 phần chính: mở đầu từ lý do chọn đề tài và mục tiêu; "
        "tóm lược cơ sở toán học; giới thiệu bộ dữ liệu Trà Vinh và kiến trúc hệ thống; "
        "báo cáo toàn bộ kết quả thực nghiệm (gồm cả 3 phần mở rộng); minh họa demo ứng dụng Streamlit; "
        "và khép lại với kết luận, hạn chế cùng hướng phát triển."
    )

    # ==========================================================================
    # SLIDE 3: ĐẶT VẤN ĐỀ & MỤC TIÊU ĐỀ TÀI
    # ==========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_header_footer(s3, "1. ĐẶT VẤN ĐỀ VÀ MỤC TIÊU NGHIÊN CỨU", "Vì sao chọn bài toán định giá nhà đất bằng Hồi quy tuyến tính?", 3, total)

    add_card(
        s3, 0.55, 1.35, 5.95, 5.40,
        "Thực trạng & Lý do chọn đề tài",
        [
            ("Thị trường dị biệt: ", "Giá nhà đất tại Trà Vinh phân hóa mạnh theo phường/xã, diện tích, mặt tiền, loại đường và pháp lý."),
            ("Định giá thủ công còn hạn chế: ", "Phụ thuộc cảm tính môi giới, tốn 3–7 ngày thẩm định và khó tổng hợp nhiều yếu tố đồng thời."),
            ("Ưu thế Hồi quy tuyến tính: ", "Nhanh, nền tảng toán chặt chẽ và giải thích minh bạch mức cộng/trừ của từng đặc trưng."),
            ("Giá trị học thuật: ", "Tự cài đặt Gradient Descent từ gốc (NumPy & C/ctypes) thay vì chỉ gọi thư viện như 'hộp đen'."),
        ],
        font_size=14.5,
    )

    add_card(
        s3, 6.80, 1.35, 5.98, 5.40,
        "Mục tiêu & Phạm vi thực hiện (Đầy đủ + 3 Mở rộng)",
        [
            ("Quy trình ML chuẩn: ", "EDA, điền thiếu, lọc ngoại lai IQR, One-Hot và chuẩn hóa chống Data Leakage."),
            ("Tự cài đặt & Đối chiếu: ", "Viết Batch Gradient Descent bằng NumPy, thử nghiệm Learning Rate/chuẩn hóa, so sánh scikit-learn."),
            ("Mở rộng 1 – Dữ liệu Trà Vinh: ", "500 mẫu, 11 thuộc tính tại 12 khu vực TP. Trà Vinh, Châu Thành, Càng Long."),
            ("Mở rộng 2 – Đa thức & Ridge/Lasso: ", "Minh họa Overfitting bậc 1–4 và kiểm soát bằng phạt L2/L1."),
            ("Mở rộng 3 – Lõi C (ctypes): ", "Cài đặt GD bằng C (gd_core.dll), benchmark tốc độ và tích hợp web Streamlit 6 tab."),
        ],
        bg_color=SOFT_BLUE,
        font_size=14.0,
    )

    add_notes(
        s3,
        "Về lý do chọn đề tài, định giá nhà đất thực tế thường mang tính chủ quan và chậm. "
        "Mô hình Hồi quy tuyến tính cho phép định giá tức thì và đặc biệt là giải thích rõ yếu tố nào làm tăng hoặc giảm giá. "
        "Trong đồ án này, em không chỉ hoàn thành đầy đủ phần cơ bản mà còn hiện thực hóa trọn vẹn cả 3 phần mở rộng khuyến khích: "
        "dữ liệu nhà đất Trà Vinh, Hồi quy đa thức – Ridge/Lasso, và viết lõi thuật toán bằng ngôn ngữ C gọi qua ctypes."
    )

    # ==========================================================================
    # SLIDE 4: CƠ SỞ LÝ THUYẾT – LINEAR REGRESSION & GRADIENT DESCENT
    # ==========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_header_footer(s4, "2. CƠ SỞ LÝ THUYẾT: HỒI QUY TUYẾN TÍNH & GRADIENT DESCENT", "Nền tảng toán học cho mô hình tự cài đặt (NumPy & C)", 4, total)

    add_card(
        s4, 0.55, 1.35, 6.0, 2.55,
        "Mô hình tuyến tính & Hàm mất mát MSE",
        [
            ("Hàm dự đoán: ", "ŷ = Xw + b  (w ∈ ℝᵈ: trọng số, b ∈ ℝ: hệ số chặn)."),
            ("Hàm mất mát MSE: ", "L(w, b) = (1/n) · Σ (ŷᵢ − yᵢ)²  (hàm lồi, có cực tiểu toàn cục)."),
            ("Nghiệm giải tích (sklearn): ", "Giải bằng phân rã ma trận SVD – độ phức tạp O(nd² + d³)."),
        ],
        font_size=14.0,
    )

    add_card(
        s4, 0.55, 4.15, 6.0, 2.60,
        "Thuật toán Batch Gradient Descent",
        [
            ("Đạo hàm theo w: ", "∇_w L = (2/n) · Xᵀ (Xw + b − y)"),
            ("Đạo hàm theo b: ", "∂L/∂b = (2/n) · Σ (ŷᵢ − yᵢ)"),
            ("Cập nhật lặp: ", "w ← w − α·∇_w L ;   b ← b − α·∂L/∂b"),
        ],
        bg_color=SOFT_BLUE,
        font_size=14.0,
    )

    add_card(
        s4, 6.85, 1.35, 5.93, 5.40,
        "Hai yếu tố quyết định sự hội tụ",
        [
            ("1. Tốc độ học Learning Rate (α): ", "α quá nhỏ → hội tụ chậm; α phù hợp (0.05–0.15) → hội tụ nhanh; α quá lớn → nhảy vượt đáy gây phân kỳ (NaN)."),
            ("2. Chuẩn hóa đặc trưng (Feature Scaling): ", "Khi năm xây dựng (~2020) lệch lớn so với One-Hot (0/1), mặt phẳng loss bị kéo dẹt dễ phân kỳ."),
            ("StandardScaler (Z-score): ", "x' = (x − μ) / σ đưa mọi đặc trưng về trung bình 0, độ lệch chuẩn 1 → hội tụ ổn định nhất."),
            ("Chống rò rỉ dữ liệu (Data Leakage): ", "Chỉ fit (μ, σ) trên tập Train (80%), sau đó transform tập Test (20%) và dữ liệu mới."),
        ],
        font_size=14.0,
    )

    add_notes(
        s4,
        "Slide này tóm tắt nền tảng toán học cốt lõi. Thay vì chỉ dùng nghiệm đóng SVD của scikit-learn, "
        "em tự cài đặt thuật toán Batch Gradient Descent tối ưu hàm MSE bằng cách tính đạo hàm riêng theo w và b "
        "rồi cập nhật dần qua từng vòng lặp. Hai điểm then chốt quyết định hội tụ là tốc độ học alpha và chuẩn hóa dữ liệu "
        "StandardScaler — chỉ fit trên tập Train để tránh rò rỉ dữ liệu."
    )

    # ==========================================================================
    # SLIDE 5: CƠ SỞ LÝ THUYẾT – OVERFITTING & RIDGE / LASSO
    # ==========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_header_footer(s5, "2. CƠ SỞ LÝ THUYẾT: OVERFITTING & CHÍNH QUY HÓA", "Kiểm soát độ phức tạp mô hình bằng Ridge (L2) và Lasso (L1)", 5, total)

    add_card(
        s5, 0.55, 1.35, 12.23, 2.00,
        "Hồi quy đa thức & Đánh đổi Bias – Variance",
        [
            ("Hồi quy đa thức: ", "Mở rộng đặc trưng lũy thừa và tích chéo bậc p (với 7 biến số → bậc 4 sinh 329 đặc trưng)."),
            ("Overfitting (Quá khớp): ", "Mô hình quá phức tạp học thuộc nhiễu tập Train → Train RMSE rất thấp nhưng Test RMSE tăng vọt."),
            ("Regularization (Chính quy hóa): ", "Cộng thêm thành phần phạt độ lớn trọng số vào hàm mất mát MSE để chống quá khớp."),
        ],
        font_size=14.0,
    )

    add_clean_table(
        s5, 0.55, 3.60, 12.23, 3.15,
        ["Tiêu chí so sánh", "OLS (Không phạt)", "Ridge Regression (Phạt L2)", "Lasso Regression (Phạt L1)"],
        [
            ["Hàm mục tiêu", "MSE", "MSE + α · Σ wⱼ²", "MSE + α · Σ |wⱼ|"],
            ["Tác động lên trọng số", "Trọng số phình to khi đa cộng tuyến", "Co nhỏ đều các trọng số, ổn định ma trận", "Ép trọng số ít quan trọng về đúng 0"],
            ["Chọn lọc đặc trưng", "Không", "Không (hiếm khi bằng 0 tuyệt đối)", "Có (tạo độ thưa – Sparsity)"],
            ["Hiệu quả chống Overfit", "Kém ở bậc đa thức cao (bậc 3–4)", "Rất tốt & ổn định khi nhiều biến tương quan", "Tốt, giúp loại bỏ biến nhiễu"],
        ],
        col_widths=[2.6, 2.8, 3.45, 3.38],
        font_size=12.5,
    )

    add_notes(
        s5,
        "Khi mở rộng sang Hồi quy đa thức, số lượng đặc trưng tăng rất nhanh theo tổ hợp (7 biến lên bậc 4 thành 329 đặc trưng), "
        "dễ gây hiện tượng Overfitting. Hai kỹ thuật chính quy hóa kinh điển là Ridge (phạt L2 bình phương trọng số giúp co đều và ổn định) "
        "và Lasso (phạt L1 trị tuyệt đối giúp đưa các đặc trưng nhiễu về đúng 0, kiêm tính năng chọn lọc đặc trưng)."
    )

    # ==========================================================================
    # SLIDE 6: DỮ LIỆU NHÀ ĐẤT TRÀ VINH & PIPELINE TIỀN XỬ LÝ
    # ==========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_header_footer(s6, "3. BỘ DỮ LIỆU TRÀ VINH & QUY TRÌNH TIỀN XỬ LÝ", "500 mẫu bất động sản tại 12 khu vực hành chính & Pipeline chống Data Leakage", 6, total)

    add_kpi_box(s6, 0.55, 1.25, 2.85, 1.18, "Dữ liệu thô", f"{eda['n_rows_raw']} mẫu", f"{eda['n_cols']} thuộc tính / 12 khu vực")
    add_kpi_box(s6, 3.68, 1.25, 2.85, 1.18, "Làm sạch dữ liệu", f"{eda['total_missing']} thiếu | {eda['total_outlier_rows']} IQR", "Median/Mode + Lọc 1.5×IQR")
    add_kpi_box(s6, 6.81, 1.25, 2.85, 1.18, "Mã hóa đặc trưng", f"{eda['n_features_encoded']} đặc trưng", "One-Hot (drop_first=True)")
    add_kpi_box(s6, 9.94, 1.25, 2.84, 1.18, "Chia tập chuẩn", f"{eda['n_train']} / {eda['n_test']}", "80% Train / 20% Test")

    add_picture_fit(s6, FIG_DIR / "fig_3_3_pipeline.png", 0.55, 2.60, 12.23, 4.25)

    add_notes(
        s6,
        "Bộ dữ liệu nhà đất Trà Vinh gồm 500 mẫu với 11 thuộc tính trải rộng trên 9 phường nội ô, xã Long Đức, "
        "huyện Châu Thành và huyện Càng Long. Dữ liệu thô có sẵn 38 ô thiếu và 25 điểm ngoại lai để kiểm chứng thật quy trình làm sạch. "
        "Như sơ đồ bên dưới, sau khi điền khuyết, lọc 1.5×IQR và mã hóa One-Hot thành 23 đặc trưng, em chia 380 mẫu Train và 95 mẫu Test, "
        "đảm bảo chỉ fit StandardScaler trên tập Train rồi mới áp dụng lên Test."
    )

    # ==========================================================================
    # SLIDE 7: KIẾN TRÚC TỔNG THỂ HỆ THỐNG & CÔNG NGHỆ
    # ==========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_header_footer(s7, "3. KIẾN TRÚC PHÂN TẦNG & TỔ CHỨC HỆ THỐNG", "Tách biệt dữ liệu, tiền xử lý, 3 động cơ thuật toán song song và giao diện web", 7, total)

    add_picture_fit(s7, FIG_DIR / "fig_3_2_architecture.png", 0.45, 1.25, 8.15, 5.65)

    add_card(
        s7, 8.78, 1.30, 4.00, 5.50,
        "Công nghệ & Thiết kế nổi bật",
        [
            ("Python 3.12 + NumPy/Pandas: ", "Tiền xử lý & tự cài đặt GD vector hóa."),
            ("Ngôn ngữ C + ctypes: ", "Biên dịch gd_core.c → gd_core.dll (/O2 /MT), truyền con trỏ zero-copy."),
            ("scikit-learn: ", "Đối chiếu OLS (SVD) và mở rộng Polynomial/Ridge/Lasso."),
            ("Streamlit + Plotly: ", "Ứng dụng web 6 tab tương tác, hỗ trợ upload CSV tùy chỉnh."),
            ("Chuẩn Repo TVU & Docker: ", "Đủ scr/, setup/, thesis/, progress-report/, docker/."),
        ],
        font_size=13.0,
    )

    add_notes(
        s7,
        "Hệ thống được thiết kế theo kiến trúc 4 tầng rõ ràng. Tầng lõi thuật toán chạy song song 3 động cơ độc lập: "
        "NumPy GD tự viết, lõi C biên dịch DLL gọi qua ctypes và scikit-learn, tất cả cùng dùng chung tập dữ liệu đã chuẩn hóa "
        "để đối chiếu công bằng. Cấu trúc kho GitHub tuân thủ đúng Mục 4.2 của Khoa CNTT và có sẵn Docker để triển khai nhanh."
    )

    # ==========================================================================
    # SLIDE 8: KẾT QUẢ KHÁM PHÁ DỮ LIỆU (EDA) TRÀ VINH
    # ==========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_header_footer(s8, "4. KẾT QUẢ KHÁM PHÁ DỮ LIỆU (EDA) NHÀ ĐẤT TRÀ VINH", "Phân bố giá theo 12 khu vực và ma trận tương quan Pearson (n = 475 mẫu sạch)", 8, total)

    add_picture_fit(s8, FIG_DIR / "fig_4_2_eda_area_location.png", 0.45, 1.22, 7.65, 4.35)
    add_picture_fit(s8, FIG_DIR / "fig_4_3_eda_corr_heatmap.png", 8.20, 1.22, 4.65, 4.35)

    add_card(
        s8, 0.55, 5.68, 12.23, 1.22,
        "Nhận xét từ EDA:",
        [
            ("Phân tầng rõ theo vị trí & đường: ", "Giá trung vị giảm đều từ Phường 1–3 (~6,5–7,3 tỷ) ra Long Đức, Châu Thành, Càng Long (~2,5–3,3 tỷ); mặt tiền vượt trội hẻm xe máy."),
            ("Tương quan tuyến tính mạnh: ", "Số phòng ngủ (+0,584), Diện tích (+0,558), Số WC (+0,529) tương quan thuận; Khoảng cách trung tâm (−0,572) tương quan nghịch."),
        ],
        bg_color=SOFT_BLUE,
        font_size=12.0,
    )

    add_notes(
        s8,
        "Qua biểu đồ khám phá dữ liệu trên 475 mẫu sạch, ta thấy rõ hai quy luật sát thực tế thị trường Trà Vinh: "
        "giá nhà phân tầng rõ rệt từ lõi trung tâm Phường 1, 2, 3 ra tới xã Long Đức và các huyện; "
        "đồng thời ma trận tương quan Pearson cho thấy tương quan tuyến tính rất mạnh giữa diện tích, số phòng, khoảng cách trung tâm với giá bán."
    )

    # ==========================================================================
    # SLIDE 9: KẾT QUẢ GRADIENT DESCENT, LEARNING RATE & CHUẨN HÓA
    # ==========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_header_footer(s9, "4. KẾT QUẢ HUẤN LUYỆN GRADIENT DESCENT & THỬ NGHIỆM", "Đường cong mất mát MSE, khảo sát Learning Rate và tác động chuẩn hóa dữ liệu", 9, total)

    add_picture_fit(s9, FIG_DIR / "fig_4_4_gd_loss_convergence.png", 0.45, 1.22, 5.95, 3.85)
    add_picture_fit(s9, FIG_DIR / "fig_4_5_lr_and_scaling.png", 6.50, 1.22, 6.35, 3.85)

    add_clean_table(
        s9, 0.55, 5.18, 12.23, 1.72,
        ["Thí nghiệm", "α = 0.001 (800 vòng)", "α = 0.05 (800 vòng)", "α = 0.15 (800 vòng)", "α = 0.50", "Raw (Không chuẩn hóa, α=0.05)"],
        [
            ["Test RMSE / Trạng thái", "1.2600 (Chậm)", "0.3575 (Ổn định)", "0.3463 (Tốt nhất)", "Phân kỳ vòng 28", "Phân kỳ ngay vòng 2!"],
        ],
        col_widths=[2.5, 1.9, 1.9, 1.9, 1.83, 2.2],
        font_size=11.0,
    )

    add_notes(
        s9,
        "Hình bên trái cho thấy MSE của NumPy GD và C Core GD chồng khít lên nhau, giảm hơn 99,6% từ 31,40 xuống 0,1017 "
        "và tiệm cận sát nghiệm scikit-learn. Thí nghiệm bên phải chứng minh rõ lý thuyết: nếu Learning rate quá nhỏ (0.001) sẽ hội tụ chậm, "
        "quá lớn (0.5) sẽ phân kỳ ở vòng 28; và đặc biệt nếu không chuẩn hóa dữ liệu (Raw), thuật toán phân kỳ ngay vòng lặp thứ 2."
    )

    # ==========================================================================
    # SLIDE 10: ĐỐI CHIẾU NUMPY GD, C CORE & SCIKIT-LEARN
    # ==========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_header_footer(s10, "4. ĐỐI CHIẾU HIỆU NĂNG: NUMPY GD vs. C CORE vs. SCIKIT-LEARN", "Độ chính xác trên tập Test (95 mẫu) và phân tích sai số phần dư", 10, total)

    add_kpi_box(s10, 0.55, 1.22, 2.85, 1.15, "Test MAE", f"{m_np['test']['MAE']:.4f} tỷ", "~271 triệu VNĐ")
    add_kpi_box(s10, 3.68, 1.22, 2.85, 1.15, "Test RMSE", f"{m_np['test']['RMSE']:.4f} tỷ", "Train: 0.3189 (Không overfit)")
    add_kpi_box(s10, 6.81, 1.22, 2.85, 1.15, "Test R²", f"{m_np['test']['R2']:.4f}", "Giải thích 95,19% biến thiên")
    add_kpi_box(s10, 9.94, 1.22, 2.84, 1.15, "Lệch C vs. NumPy", "1.39 × 10⁻¹⁶", "Trùng khớp độ chính xác máy")

    add_clean_table(
        s10, 0.55, 2.50, 12.23, 1.48,
        ["Mô hình", "Train RMSE", "Test MAE", "Test RMSE", "Test R²", "MAPE (%)", "Thời gian (ms)"],
        [
            ["NumPy GD (Tự cài đặt)", f"{m_np['train']['RMSE']:.4f}", f"{m_np['test']['MAE']:.4f}", f"{m_np['test']['RMSE']:.4f}", f"{m_np['test']['R2']:.4f}", f"{m_np['test']['MAPE (%)']:.2f}%", f"{m_np['time_ms']:.2f}"],
            ["C Core GD (ctypes)", f"{m_c['train']['RMSE']:.4f}", f"{m_c['test']['MAE']:.4f}", f"{m_c['test']['RMSE']:.4f}", f"{m_c['test']['R2']:.4f}", f"{m_c['test']['MAPE (%)']:.2f}%", f"{m_c['time_ms']:.2f}"],
            ["scikit-learn LinearRegression", f"{m_sk['train']['RMSE']:.4f}", f"{m_sk['test']['MAE']:.4f}", f"{m_sk['test']['RMSE']:.4f}", f"{m_sk['test']['R2']:.4f}", f"{m_sk['test']['MAPE (%)']:.2f}%", f"{m_sk['time_ms']:.2f}"],
        ],
        col_widths=[3.43, 1.5, 1.45, 1.45, 1.45, 1.45, 1.5],
        font_size=11.5,
    )

    add_picture_fit(s10, FIG_DIR / "fig_4_6_actual_vs_pred_residuals.png", 0.55, 4.08, 12.23, 2.85)

    add_notes(
        s10,
        "Khi đối chiếu trên tập Test 95 mẫu, cả bản tự cài đặt NumPy và lõi C đều đạt MAE 0,2711 tỷ, RMSE 0,3506 tỷ, "
        "R² 0,9519 (MAPE dưới 5%), rất sát nghiệm giải tích của scikit-learn (R² = 0,9532). "
        "Biểu đồ bên dưới cho thấy các điểm dự đoán bám rất sát đường lý tưởng y = x và phần dư phân bố đối xứng quanh 0."
    )

    # ==========================================================================
    # SLIDE 11: MỞ RỘNG 1 – HỒI QUY ĐA THỨC, OVERFITTING & RIDGE/LASSO
    # ==========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_header_footer(s11, "4. MỞ RỘNG 1: HỒI QUY ĐA THỨC, OVERFITTING & RIDGE/LASSO", "Khảo sát đa thức bậc 1–4 đa biến, đường cong 2D và tính thưa Sparsity của Lasso", 11, total)

    poly_rows = [
        [
            f"Bậc {r['Bậc đa thức']}",
            str(r["Số đặc trưng"]),
            f"{r['OLS Train RMSE']:.4f}",
            f"{r['OLS Test RMSE']:.4f}",
            f"{r['Ridge Test RMSE']:.4f}",
            f"{r['Lasso Test RMSE']:.4f}",
        ]
        for r in stats["polynomial"]
    ]
    add_clean_table(
        s11, 0.55, 1.22, 12.23, 1.80,
        ["Bậc đa thức", "Số đặc trưng", "OLS Train RMSE", "OLS Test RMSE (Dễ Overfit)", "Ridge Test RMSE (α=10)", "Lasso Test RMSE (α=0.03)"],
        poly_rows,
        col_widths=[1.7, 1.6, 2.1, 2.53, 2.15, 2.15],
        font_size=11.5,
    )

    add_picture_fit(s11, FIG_DIR / "fig_4_8_poly_overfitting.png", 0.45, 3.12, 6.20, 3.78)
    add_picture_fit(s11, FIG_DIR / "fig_4_9_ridge_lasso_alpha.png", 6.75, 3.12, 6.10, 3.78)

    add_notes(
        s11,
        "Ở phần mở rộng thứ nhất, khi nâng bậc đa thức lên bậc 4 (329 đặc trưng trên 380 mẫu Train), "
        "mô hình OLS thông thường bị Overfitting cực nặng: Train RMSE giảm xuống 0,3963 nhưng Test RMSE vọt lên 2,2922 tỷ (R² âm). "
        "Khi áp dụng Ridge và Lasso, Test RMSE được kéo về lại 0,6162 và 0,6536 tỷ; đồng thời hình bên phải cho thấy Lasso tự động đưa nhiều trọng số nhiễu về 0."
    )

    # ==========================================================================
    # SLIDE 12: MỞ RỘNG 2 – LÕI C (CTYPES) & BENCHMARK TỐC ĐỘ
    # ==========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_header_footer(s12, "4. MỞ RỘNG 2: LÕI THUẬT TOÁN C (CTYPES) & BENCHMARK TỐC ĐỘ", "Loại bỏ chi phí vòng lặp Python bằng mã máy C (/O2 /MT) và truyền con trỏ trực tiếp", 12, total)

    # Dải kiến trúc cầu nối C ngắn gọn
    flow_box = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(1.22), Inches(12.23), Inches(0.62))
    flow_box.adjustments[0] = 0.2
    flow_box.fill.solid()
    flow_box.fill.fore_color.rgb = SOFT_BLUE
    flow_box.line.color.rgb = NAVY
    pf = flow_box.text_frame.paragraphs[0]
    pf.alignment = PP_ALIGN.CENTER
    rf = pf.add_run()
    rf.text = "gd_core.c (C thuần, duyệt row-major)  ──[MSVC /O2 /MT]──►  gd_core.dll  ◄──[ctypes zero-copy float64*]──  app.py (Python)"
    rf.font.name = FONT_MAIN
    rf.font.size = Pt(13)
    rf.font.bold = True
    rf.font.color.rgb = NAVY

    add_picture_fit(s12, FIG_DIR / "fig_4_10_c_vs_numpy_benchmark.png", 0.45, 1.98, 7.75, 4.88)

    b_rows = [
        [f"{int(r['n_samples']):,}", f"{r['c_time_ms']:.1f}", f"{r['numpy_time_ms']:.1f}", f"{r['speedup_c_vs_numpy']:.2f}×"]
        for r in stats["benchmark"]
    ]
    add_clean_table(
        s12, 8.35, 2.02, 4.43, 2.40,
        ["N mẫu", "C (ms)", "NumPy (ms)", "Speedup"],
        b_rows,
        col_widths=[1.15, 1.05, 1.18, 1.05],
        font_size=11.0,
    )

    add_card(
        s12, 8.35, 4.55, 4.43, 2.30,
        "Phân tích hiệu năng",
        [
            ("Dữ liệu thực (N=380–500): ", "C nhanh hơn 2,15× – 2,32× nhờ xóa overhead vòng lặp Python."),
            ("Dữ liệu lớn (N=25.000): ", "C nhanh hơn 1,27× do không cấp phát mảng tạm mỗi vòng."),
            ("Độ chính xác: ", "Lệch trọng số = 0,0 (trùng khớp từng bit float64)."),
        ],
        font_size=11.8,
    )

    add_notes(
        s12,
        "Ở phần mở rộng lõi C, toàn bộ vòng lặp Gradient Descent được viết bằng C thuần trong gd_core.c, "
        "biên dịch thành gd_core.dll và gọi trực tiếp từ Python qua ctypes mà không sao chép dữ liệu. "
        "Trên kích thước thực tế 380–500 mẫu, bản C nhanh hơn NumPy hơn 2 lần; ở quy mô 25.000 mẫu, C cũng nhanh hơn 1,27 lần "
        "nhờ không cấp phát mảng trung gian mỗi vòng lặp, trong khi trọng số trùng khớp tuyệt đối."
    )

    # ==========================================================================
    # SLIDE 13: ẢNH CHỤP THỰC TẾ GIAO DIỆN STREAMLIT (1/2) - TAB 1 & TAB 2
    # ==========================================================================
    def add_framed_screenshot(slide, img_path: Path, left: float, top: float, width: float, height: float, caption: str) -> None:
        frame = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
        )
        frame.adjustments[0] = 0.025
        frame.fill.solid()
        frame.fill.fore_color.rgb = LIGHT_BG
        frame.line.color.rgb = NAVY
        frame.line.width = Pt(1.25)

        add_picture_fit(slide, img_path, left + 0.10, top + 0.10, width - 0.20, height - 0.64)

        tb_cap = slide.shapes.add_textbox(
            Inches(left + 0.12), Inches(top + height - 0.50), Inches(width - 0.24), Inches(0.44)
        )
        tf_cap = tb_cap.text_frame
        tf_cap.word_wrap = True
        p_cap = tf_cap.paragraphs[0]
        p_cap.alignment = PP_ALIGN.CENTER
        r_cap = p_cap.add_run()
        r_cap.text = caption
        r_cap.font.name = FONT_MAIN
        r_cap.font.size = Pt(11.5)
        r_cap.font.bold = True
        r_cap.font.color.rgb = NAVY

    s13_ui1 = prs.slides.add_slide(blank_layout)
    add_header_footer(
        s13_ui1,
        "5. HÌNH ẢNH THỰC TẾ GIAO DIỆN ỨNG DỤNG STREAMLIT (1/2)",
        "Ảnh chụp trực tiếp trên trình duyệt: Tab 1 (EDA & Tiền xử lý) và Tab 2 (Gradient Descent & Đối chiếu)",
        13,
        total,
    )
    add_framed_screenshot(
        s13_ui1,
        FIG_DIR / "ui_tab1_eda.png",
        0.48,
        1.24,
        6.08,
        5.62,
        "Tab 1: Giao diện tổng quan, Sidebar cấu hình, KPI 500 → 475 mẫu và tóm tắt tiền xử lý",
    )
    add_framed_screenshot(
        s13_ui1,
        FIG_DIR / "ui_tab2_gd.png",
        6.78,
        1.24,
        6.08,
        5.62,
        "Tab 2: Đường cong mất mát MSE trực tiếp & bảng đối chiếu NumPy GD, C Core (20,5 ms), sklearn",
    )
    add_notes(
        s13_ui1,
        "Đây là hình ảnh chụp thực tế ứng dụng Streamlit khi chạy trên trình duyệt. "
        "Bên trái là Tab 1 hiển thị thanh cấu hình siêu tham số bên Sidebar, thống kê 500 mẫu thô, 38 ô thiếu, 25 ngoại lai IQR và bảng kiểm tra thiếu dữ liệu. "
        "Bên phải là Tab 2 vẽ trực tiếp đường cong mất mát MSE của NumPy GD và C Core GD cùng bảng đối chiếu thời gian chạy thực tế ngay bên dưới."
    )

    # ==========================================================================
    # SLIDE 14: ẢNH CHỤP THỰC TẾ GIAO DIỆN STREAMLIT (2/2) - TAB 4 & TAB 6
    # ==========================================================================
    s14_ui2 = prs.slides.add_slide(blank_layout)
    add_header_footer(
        s14_ui2,
        "5. HÌNH ẢNH THỰC TẾ GIAO DIỆN ỨNG DỤNG STREAMLIT (2/2)",
        "Ảnh chụp trực tiếp trên trình duyệt: Tab 4 (Demo Dự đoán giá nhà) và Tab 6 (Lõi C & Benchmark)",
        14,
        total,
    )
    add_framed_screenshot(
        s14_ui2,
        FIG_DIR / "ui_tab4_demo.png",
        0.48,
        1.24,
        6.08,
        5.62,
        "Tab 4: Form nhập thông số → Giá dự đoán (kèm ±RMSE), đối chiếu 5 mô hình & giải thích đóng góp",
    )
    add_framed_screenshot(
        s14_ui2,
        FIG_DIR / "ui_tab6_benchmark.png",
        6.78,
        1.24,
        6.08,
        5.62,
        "Tab 6: Nạp thành công gd_core.dll qua ctypes, chạy Benchmark trực tiếp & kiểm chứng lệch 2.22e-16",
    )
    add_notes(
        s14_ui2,
        "Tiếp theo là hai màn hình thực tế quan trọng nhất khi demo. "
        "Bên trái là Tab 4: người dùng nhập thông số căn nhà và bấm nút dự đoán, hệ thống trả về hộp giá dự đoán nổi bật kèm khoảng sai số ±RMSE, "
        "bảng đối chiếu 5 mô hình và biểu đồ giải thích yếu tố nào cộng hoặc trừ vào giá. "
        "Bên phải là Tab 6 chứng minh thư viện gd_core.dll đã nạp thành công và cho phép chạy Benchmark C vs. NumPy trực tiếp trên giao diện."
    )

    # ==========================================================================
    # SLIDE 15: KỊCH BẢN THỬ NGHIỆM DỰ ĐOÁN NHÀ ĐẤT TRÀ VINH
    # ==========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_header_footer(s13, "5. KỊCH BẢN THỬ NGHIỆM DỰ ĐOÁN NHÀ ĐẤT TRÀ VINH", "Kết quả dự đoán 4 căn nhà mẫu và phân rã mức đóng góp từng yếu tố", 15, total)

    d_rows = [
        [h["mo_ta"], f"{h['dien_tich']:.0f} m²", f"{h['pred_np']:.2f} tỷ", f"{h['pred_sk']:.2f} tỷ", f"{h['don_gia_tr_m2']:.1f} tr/m²"]
        for h in stats["demo_houses"]
    ]
    add_clean_table(
        s13, 0.55, 1.24, 12.23, 1.95,
        ["Kịch bản nhà đất thử nghiệm tại Trà Vinh", "Diện tích", "NumPy / C GD", "sklearn LR", "Đơn giá ước tính"],
        d_rows,
        col_widths=[5.53, 1.5, 1.75, 1.65, 1.8],
        font_size=11.5,
    )

    add_picture_fit(s13, FIG_DIR / "fig_4_11_demo_explanation.png", 0.45, 3.30, 7.65, 3.60)

    add_card(
        s13, 8.28, 3.34, 4.50, 3.52,
        "6 Tab chức năng của Streamlit App",
        [
            ("Tab 1 – EDA & Tiền xử lý: ", "Lọc khu vực, biểu đồ tương quan, upload CSV."),
            ("Tab 2 – Gradient Descent: ", "Chỉnh α, epochs, chuẩn hóa trực tiếp."),
            ("Tab 3 – Đánh giá: ", "MAE, RMSE, R², Actual vs. Pred, Residuals."),
            ("Tab 4 – Demo Dự đoán: ", "Nhập thông số → giá + khoảng ±RMSE + giải thích."),
            ("Tab 5 & 6 – Mở rộng: ", "Đa thức/Ridge/Lasso & Benchmark C trực tiếp."),
        ],
        bg_color=SOFT_BLUE,
        font_size=12.0,
    )

    add_notes(
        s13,
        "Đây là kết quả thử nghiệm 4 căn nhà mẫu từ Phường 1 (8,32 tỷ, tương đương 69,3 triệu/m²) đến Huyện Càng Long (2,20 tỷ, 12,2 triệu/m²). "
        "Cả 3 động cơ NumPy, C và scikit-learn cho kết quả nhất quán. Biểu đồ giải thích bên trái chỉ rõ giá cơ sở là 5,40 tỷ, "
        "vị trí Phường 1, mặt tiền đường lớn và số tầng đóng góp cộng thêm bao nhiêu tỷ vào mức giá 8,32 tỷ. "
        "(Sau slide này em xin phép chuyển sang demo trực tiếp trên trình duyệt Streamlit nếu quý thầy cô yêu cầu.)"
    )

    # ==========================================================================
    # SLIDE 16: KẾT LUẬN, HẠN CHẾ & HƯỚNG PHÁT TRIỂN
    # ==========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_header_footer(s14, "6. KẾT LUẬN, HẠN CHẾ VÀ HƯỚNG PHÁT TRIỂN", "Tổng kết những kết quả đạt được và định hướng hoàn thiện hệ thống", 16, total)

    add_card(
        s14, 0.55, 1.35, 5.95, 5.42,
        "Kết luận – Kết quả đạt được",
        [
            ("Hoàn thành trọn vẹn Đề tài 8: ", "Đáp ứng đầy đủ yêu cầu cơ bản và cả 3 phần mở rộng khuyến khích."),
            ("Độ chính xác cao: ", "Mô hình tự cài đặt đạt R² = 0,9519, MAE = 0,2711 tỷ VNĐ, MAPE = 4,98% trên dữ liệu nhà đất Trà Vinh."),
            ("Minh chứng lý thuyết chặt chẽ: ", "Khảo sát rõ Learning Rate, chuẩn hóa dữ liệu, Overfitting bậc 4 và hiệu quả Ridge/Lasso."),
            ("Tối ưu tốc độ bằng C (ctypes): ", "Trùng khớp trọng số tuyệt đối với NumPy (1,39×10⁻¹⁶), nhanh hơn 2,32× trên tập dữ liệu thực tế."),
            ("Sản phẩm dễ triển khai: ", "Web Streamlit 6 tab, kiểm thử 0 lỗi, có sẵn script cài đặt và Docker."),
        ],
        bg_color=SOFT_BLUE,
        font_size=13.5,
    )

    add_card(
        s14, 6.80, 1.35, 5.98, 2.30,
        "Hạn chế hiện tại",
        [
            ("Dữ liệu: ", "Mô phỏng tham khảo theo 12 khu vực, chưa kết nối giao dịch công chứng thực thời gian thực."),
            ("Thuật toán & C: ", "Giả định tuyến tính thuần; lõi C hiện chạy đơn luồng chưa dùng OpenMP/AVX2."),
        ],
        font_size=13.5,
    )

    add_card(
        s14, 6.80, 3.85, 5.98, 2.92,
        "Hướng phát triển tiếp theo",
        [
            ("1. Dữ liệu & Bản đồ GIS: ", "Thu thập dữ liệu rao bán thực định kỳ kèm tọa độ GPS, bản đồ nhiệt giá đất."),
            ("2. Mở rộng mô hình: ", "Tích hợp Random Forest, XGBoost kết hợp SHAP giải thích phi tuyến."),
            ("3. Song song hóa lõi C & API: ", "Bổ sung OpenMP/AVX2, Adam bằng C và đóng gói REST API (FastAPI)."),
        ],
        font_size=13.5,
    )

    add_notes(
        s14,
        "Tóm lại, đồ án đã hoàn thành toàn bộ mục tiêu đề ra cả về cơ bản lẫn 3 phần mở rộng với độ chính xác R² trên 95% "
        "và lõi C tăng tốc hơn 2 lần. Em cũng nhìn nhận rõ các hạn chế về nguồn dữ liệu giao dịch thực và lõi C đơn luồng, "
        "từ đó đề xuất 3 hướng phát triển cụ thể: tích hợp bản đồ GIS, mở rộng XGBoost + SHAP và song song hóa C bằng OpenMP."
    )

    # ==========================================================================
    # SLIDE 15: CẢM ƠN & HỎI ĐÁP (Q&A)
    # ==========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s15, NAVY)

    add_picture_fit(s15, FIG_DIR / "tvu_logo.png", 5.55, 0.75, 2.2, 2.2)

    tb_end = s15.shapes.add_textbox(Inches(1.0), Inches(3.15), Inches(11.333), Inches(3.8))
    tf_e = tb_end.text_frame
    tf_e.word_wrap = True

    p_thk = tf_e.paragraphs[0]
    p_thk.alignment = PP_ALIGN.CENTER
    r_thk = p_thk.add_run()
    r_thk.text = "TRÂN TRỌNG CẢM ƠN QUÝ THẦY CÔ ĐÃ LẮNG NGHE!"
    r_thk.font.name = FONT_MAIN
    r_thk.font.size = Pt(28)
    r_thk.font.bold = True
    r_thk.font.color.rgb = WHITE

    p_qa = tf_e.add_paragraph()
    p_qa.alignment = PP_ALIGN.CENTER
    p_qa.space_before = Pt(14)
    r_qa = p_qa.add_run()
    r_qa.text = "Rất mong nhận được ý kiến đóng góp và câu hỏi từ Hội đồng (Q&A)"
    r_qa.font.name = FONT_MAIN
    r_qa.font.size = Pt(16.5)
    r_qa.font.color.rgb = SOFT_TEAL

    p_git = tf_e.add_paragraph()
    p_git.alignment = PP_ALIGN.CENTER
    p_git.space_before = Pt(32)
    r_git1 = p_git.add_run()
    r_git1.text = "GitHub Repository:\n"
    r_git1.font.name = FONT_MAIN
    r_git1.font.size = Pt(13)
    r_git1.font.bold = True
    r_git1.font.color.rgb = SOFT_BLUE

    r_git2 = p_git.add_run()
    r_git2.text = GITHUB_URL
    r_git2.font.name = FONT_MAIN
    r_git2.font.size = Pt(13.5)
    r_git2.font.color.rgb = WHITE

    p_ct = tf_e.add_paragraph()
    p_ct.alignment = PP_ALIGN.CENTER
    p_ct.space_before = Pt(16)
    r_ct = p_ct.add_run()
    r_ct.text = "Sinh viên: [Họ và tên sinh viên]  |  MSSV: 170123617  |  Lớp: DX23TT80161  |  Email: [email@st.tvu.edu.vn]"
    r_ct.font.name = FONT_MAIN
    r_ct.font.size = Pt(12.5)
    r_ct.font.color.rgb = SOFT_BLUE

    add_notes(
        s15,
        "Phần trình bày của em đến đây là kết thúc. Em xin chân thành cảm ơn quý thầy cô trong Hội đồng đã lắng nghe "
        "và rất mong nhận được những nhận xét, câu hỏi góp ý để hoàn thiện hơn. Em xin sẵn sàng demo ứng dụng trực tiếp ạ."
    )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    print(f"Đã tạo thành công bộ slide thuyết trình ({len(prs.slides)} slides) tại: {OUT_PATH}")
    return OUT_PATH


if __name__ == "__main__":
    build_presentation()
