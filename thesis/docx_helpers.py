"""
Bộ hàm tiện ích định dạng tài liệu Word (.docx) tuân thủ 100% Quy định trình bày
Thực tập Đồ án của Trường Kỹ thuật và Công nghệ – Khoa CNTT – Đại học Trà Vinh:
- Khổ giấy A4 (21.0 x 29.7 cm)
- Lề: Trên 2.0 cm, Dưới 2.0 cm, Trái 3.0 cm, Phải 1.5 cm
- Font Unicode: Times New Roman, cỡ chữ 13pt
- Dãn dòng: 1.5 lines; khoảng cách đoạn Before/After: 6pt
- Đánh số trang ở góc phải dưới (không đánh số bìa; La Mã phần mở đầu; Ả-rập từ Mở đầu trở đi)
"""

from pathlib import Path
from typing import List, Optional, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


TVU_BLUE = RGBColor(8, 58, 140)
DARK_TEXT = RGBColor(0, 0, 0)
MUTED_GRAY = RGBColor(80, 80, 80)


def setup_section_margins(section) -> None:
    """Thiết lập khổ A4 và lề chuẩn TVU: Trên 2cm, Dưới 2cm, Trái 3cm, Phải 1.5cm."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.footer_distance = Cm(1.0)
    section.header_distance = Cm(1.0)


def apply_cover_page_border(section, double_border: bool = True) -> None:
    """Thêm khung viền trang bìa chuẩn đồ án (chỉ áp dụng cho Section bìa chính)."""
    sectPr = section._sectPr
    pgBorders = OxmlElement("w:pgBorders")
    pgBorders.set(qn("w:offsetFrom"), "page")
    val = "double" if double_border else "single"
    sz = "12" if double_border else "6"
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), val)
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), "24")
        b.set(qn("w:color"), "083A8C")
        pgBorders.append(b)
    sectPr.append(pgBorders)


def set_page_number_format(section, num_fmt: str = "decimal", start: Optional[int] = None) -> None:
    """Thiết lập kiểu đánh số trang ('lowerRoman' hoặc 'decimal') và số bắt đầu."""
    sectPr = section._sectPr
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), num_fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)


def add_page_number_footer(section) -> None:
    """Thêm số trang tự động ở góc phải dưới (Times New Roman 12pt)."""
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run_begin = p.add_run()
    run_begin.font.name = "Times New Roman"
    run_begin.font.size = Pt(12)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = p.add_run()
    run_instr.font.name = "Times New Roman"
    run_instr.font.size = Pt(12)
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    run_instr._r.append(instr)

    run_sep = p.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_end = p.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def configure_base_styles(doc: Document) -> None:
    """Cấu hình Style chuẩn Normal, Heading 1/2/3 theo đúng quy định TVU."""
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = DARK_TEXT
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_before = Pt(6)
    normal.paragraph_format.space_after = Pt(6)

    # Đảm bảo Times New Roman cho cả font EastAsia / Complex Script
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), "Times New Roman")

    # Heading 1: Chương
    h1 = doc.styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1.font.size = Pt(15)
    h1.font.bold = True
    h1.font.color.rgb = DARK_TEXT
    h1.paragraph_format.line_spacing = 1.5
    h1.paragraph_format.space_before = Pt(6)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Heading 2: Mục cấp 2 (1.1, 2.1...)
    h2 = doc.styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2.font.size = Pt(13.5)
    h2.font.bold = True
    h2.font.color.rgb = DARK_TEXT
    h2.paragraph_format.line_spacing = 1.5
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.keep_with_next = True

    # Heading 3: Tiểu mục cấp 3 (2.3.1...)
    h3 = doc.styles["Heading 3"]
    h3.font.name = "Times New Roman"
    h3.font.size = Pt(13)
    h3.font.bold = True
    h3.font.italic = True
    h3.font.color.rgb = DARK_TEXT
    h3.paragraph_format.line_spacing = 1.5
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(6)
    h3.paragraph_format.keep_with_next = True


def add_chapter_heading(doc: Document, title: str, page_break_before: bool = True) -> None:
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(title)
    run.font.name = "Times New Roman"
    run.font.size = Pt(15)
    run.font.bold = True
    run.font.color.rgb = DARK_TEXT


def add_h2(doc: Document, title: str) -> None:
    p = doc.add_paragraph(style="Heading 2")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(title)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13.5)
    run.font.bold = True
    run.font.color.rgb = DARK_TEXT


def add_h3(doc: Document, title: str) -> None:
    p = doc.add_paragraph(style="Heading 3")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(title)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.italic = True
    run.font.color.rgb = DARK_TEXT


def add_body(
    doc: Document,
    text: str,
    indent: bool = True,
    bold: bool = False,
    italic: bool = False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    if indent:
        p.paragraph_format.first_line_indent = Cm(1.0)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = DARK_TEXT


def add_bullet(doc: Document, lead_bold: str, text: str) -> None:
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.2)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)

    r_sym = p.add_run("–  ")
    r_sym.font.name = "Times New Roman"
    r_sym.font.size = Pt(13)

    if lead_bold:
        r_lead = p.add_run(lead_bold)
        r_lead.font.name = "Times New Roman"
        r_lead.font.size = Pt(13)
        r_lead.bold = True

    r_txt = p.add_run(text)
    r_txt.font.name = "Times New Roman"
    r_txt.font.size = Pt(13)


def add_formula(doc: Document, formula_text: str, eq_num: str) -> None:
    """Chèn công thức toán học căn giữa, đánh số phương trình căn phải bằng bảng ẩn viền."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    # Ẩn toàn bộ viền bảng
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)

    c0, c1 = tbl.rows[0].cells
    c0.width = Cm(14.3)
    c1.width = Cm(2.2)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(4)
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(formula_text)
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(13)
    r0.italic = True

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(4)
    p1.paragraph_format.space_after = Pt(4)
    r1 = p1.add_run(f"({eq_num})")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(12.5)


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_styled_table(
    doc: Document,
    caption: str,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths_cm: Optional[Sequence[float]] = None,
    font_size: float = 11.5,
) -> None:
    """Chèn bảng chuẩn học thuật: tiêu đề nằm trên bảng, header xanh nhạt, không cắt đôi dòng."""
    p_cap = doc.add_paragraph(style="Normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(8)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(12.5)
    r_cap.bold = True

    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    # Lặp lại dòng tiêu đề khi bảng tràn sang trang mới
    trPr_hdr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr_hdr.append(OxmlElement("w:tblHeader"))
    trPr_hdr.append(OxmlElement("w:cantSplit"))

    for j, h_text in enumerate(headers):
        cell = tbl.rows[0].cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "DBEAFE")
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[j])
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(str(h_text))
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True

    for i, row_vals in enumerate(rows):
        row = tbl.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if i % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[j])
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if j == 0 and len(str(val)) > 12 else WD_ALIGN_PARAGRAPH.CENTER
            if len(str(val)) > 35:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)

    # Khoảng đệm sau bảng
    p_after = doc.add_paragraph(style="Normal")
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)


def add_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 15.2) -> None:
    """Chèn hình ảnh căn giữa kèm chú thích nằm phía dưới theo quy định đồ án."""
    p_img = doc.add_paragraph(style="Normal")
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run_img = p_img.add_run()
    run_img.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph(style="Normal")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(12)
    r_cap.italic = True
    r_cap.bold = True


def add_code_block(doc: Document, code_text: str, title: Optional[str] = None) -> None:
    """Chèn khối mã nguồn với khung nền xám nhạt và font monospace gọn gàng."""
    if title:
        p_t = doc.add_paragraph(style="Normal")
        p_t.paragraph_format.space_before = Pt(6)
        p_t.paragraph_format.space_after = Pt(2)
        p_t.paragraph_format.keep_with_next = True
        rt = p_t.add_run(title)
        rt.font.name = "Times New Roman"
        rt.font.size = Pt(12)
        rt.bold = True
        rt.italic = True

    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(16.5)
    set_cell_shading(cell, "F8FAFC")
    set_table_borders(tbl)

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.12
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(code_text.rstrip())
    r.font.name = "Consolas"
    r.font.size = Pt(9.2)


def add_toc_field(doc: Document) -> None:
    """Chèn trường Mục lục tự động (Word sẽ tự điền số trang khi Update Fields)."""
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)

    r_begin = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld_begin)

    r_instr = p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    r_instr._r.append(instr)

    r_sep = p.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    r_hint = p.add_run("(Mục lục tự động — nhấn chuột phải chọn Update Field hoặc mở bằng Word để cập nhật số trang)")
    r_hint.font.name = "Times New Roman"
    r_hint.font.size = Pt(12)
    r_hint.italic = True
    r_hint.font.color.rgb = MUTED_GRAY

    r_end = p.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def enable_update_fields_on_open(doc: Document) -> None:
    """Yêu cầu Microsoft Word tự động cập nhật Mục lục và số trang khi mở file."""
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def add_cover_page(doc: Document, logo_path: Path, is_main_cover: bool = True) -> None:
    """Tạo trang Bìa chính hoặc Bìa phụ theo đúng mẫu Trường Kỹ thuật và Công nghệ – ĐH Trà Vinh."""
    def center_p(text: str, size: float, bold: bool = False, italic: bool = False,
                 before: float = 2, after: float = 2, color: RGBColor = DARK_TEXT):
        p = doc.add_paragraph(style="Normal")
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        r.font.color.rgb = color
        return p

    center_p("TRƯỜNG ĐẠI HỌC TRÀ VINH", 13.5, bold=True, before=6, after=2, color=TVU_BLUE)
    center_p("TRƯỜNG KỸ THUẬT VÀ CÔNG NGHỆ", 14, bold=True, before=0, after=2, color=TVU_BLUE)
    center_p("KHOA CÔNG NGHỆ THÔNG TIN", 14, bold=True, before=0, after=12, color=TVU_BLUE)

    p_logo = doc.add_paragraph(style="Normal")
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_before = Pt(6)
    p_logo.paragraph_format.space_after = Pt(4)
    p_logo.add_run().add_picture(str(logo_path), width=Cm(4.2))

    center_p("ISO 9001:2015", 11.5, bold=True, italic=True, before=0, after=26, color=TVU_BLUE)

    center_p("BÁO CÁO THỰC TẬP ĐỒ ÁN", 17, bold=True, before=8, after=4)
    center_p("CHUYÊN NGÀNH", 17, bold=True, before=0, after=26)

    center_p("HỒI QUY TUYẾN TÍNH DỰ ĐOÁN GIÁ NHÀ ĐẤT", 16.5, bold=True, before=10, after=8, color=TVU_BLUE)
    center_p("(Ứng dụng trên dữ liệu nhà đất Trà Vinh với NumPy, C/ctypes và Streamlit)", 13, italic=True, before=0, after=38)

    # Bảng thông tin sinh viên / GVHD căn đều đẹp mắt không viền
    tbl = doc.add_table(rows=5, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
            '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )
    info_rows = [
        ("Sinh viên thực hiện:", "[Họ và tên sinh viên]"),
        ("Lớp:", "[Mã lớp]"),
        ("MSSV:", "[Mã số sinh viên]"),
        ("Ngành:", "Công nghệ thông tin"),
        ("Giảng viên hướng dẫn:", "ThS. Nguyễn Nhứt Lam"),
    ]
    for i, (k, v) in enumerate(info_rows):
        c0, c1 = tbl.rows[i].cells
        c0.width = Cm(6.0)
        c1.width = Cm(8.0)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p0.paragraph_format.space_before = Pt(4)
        p0.paragraph_format.space_after = Pt(4)
        r0 = p0.add_run(k)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
        r0.bold = True

        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(4)
        r1 = p1.add_run(v)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(13)
        r1.bold = (i in (0, 4))

    # Đẩy dòng địa danh xuống cuối trang bìa
    p_sp = doc.add_paragraph(style="Normal")
    p_sp.paragraph_format.space_before = Pt(46 if is_main_cover else 42)
    p_sp.paragraph_format.space_after = Pt(0)

    center_p("VĨNH LONG, NĂM 2026", 13.5, bold=True, before=6, after=0)
