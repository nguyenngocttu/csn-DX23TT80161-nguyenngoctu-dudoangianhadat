"""
Script tổng hợp xây dựng quyển Báo cáo Thực tập Đồ án Chuyên ngành (.docx)
chuẩn quy định Trường Kỹ thuật và Công nghệ – Khoa CNTT – Đại học Trà Vinh.

Đầu ra:
  thesis/doc/Bao_cao_Thuc_tap_Do_an_Chuyen_nganh_Du_doan_gia_nha_dat.docx
"""

import json
from pathlib import Path
import sys

from docx import Document

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from thesis.docx_helpers import configure_base_styles, enable_update_fields_on_open
from thesis.content_front_and_ch1_ch2 import build_front_matter, build_intro_and_ch1_ch2
from thesis.content_ch3_ch4_ch5 import build_ch3_ch4_ch5_and_appendix


def main() -> Path:
    scr_dir = REPO_ROOT / "scr"
    fig_dir = scr_dir / "figures"
    stats_path = fig_dir / "experiment_stats.json"
    if not stats_path.exists():
        raise FileNotFoundError(
            f"Chưa tìm thấy {stats_path}. Hãy chạy 'python thesis/generate_report_figures.py' trước."
        )

    stats = json.loads(stats_path.read_text(encoding="utf-8"))
    logo_path = fig_dir / "tvu_logo.png"

    doc = Document()
    configure_base_styles(doc)
    enable_update_fields_on_open(doc)

    # 1. Bìa chính, Bìa phụ và Phần đầu quyển (Lời cam đoan → Tóm tắt)
    build_front_matter(doc, logo_path=logo_path, stats=stats)

    # 2. Phần Nội dung chính: Mở đầu, Chương 1, Chương 2
    build_intro_and_ch1_ch2(doc, stats=stats)

    # 3. Chương 3, Chương 4, Chương 5, Tài liệu tham khảo IEEE và Phụ lục + Link GitHub
    build_ch3_ch4_ch5_and_appendix(doc, fig_dir=fig_dir, scr_dir=scr_dir, stats=stats)

    out_dir = REPO_ROOT / "thesis" / "doc"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Bao_cao_Thuc_tap_Do_an_Chuyen_nganh_Du_doan_gia_nha_dat.docx"
    doc.save(str(out_path))
    print(f"Đã tạo thành công quyển báo cáo Word tại: {out_path}")
    return out_path


if __name__ == "__main__":
    main()
