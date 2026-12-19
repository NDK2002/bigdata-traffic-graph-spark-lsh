import re
import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import update_final_slides as slides

FORBIDDEN_TOKENS = (
    "[T3]",
    "[K7]",
    "[D1–D3]",
    "PR #10",
    "48f5357",
    "Issue #14",
    "[Trình bày:",
    "Chờ nghiệm thu",
    "Hoàng Cao Sơn",
    "81,7 MiB",
    "3.504 MB",
    "5.273 MB",
    "d05ebc49",
    "2befd6f5",
    "verify_gate_a.py",
    "gigo_data_audit.py",
    "thống nhất tại Buổi 8",
    "đồng nhất 100% giữa Mã nguồn",
)

REQUIRED_METRICS = (
    "8,11%",
    "81,8 MiB",
    "4,179",
    "2.185",
    "0,204",
    "0,516",
    "IVF-Flat",
    "IVF-PQ",
    "0,5950",
    "0,3750",
    "+graph 24D",
    "N(m + 8)",
    "19/20",
    "OpenStreetMap",
    "[20]",
    "không huấn luyện",
)

TEAM_MEMBERS = (
    "Trần Hoàng Hôn",
    "Nguyễn Duy Khang",
    "Phạm Thành Trung",
    "Vũ Văn Duy",
)


def _extract_slide_text(slide) -> str:
    parts = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            parts.append(sh.text_frame.text)
        if sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    parts.append(cell.text)
    return "\n".join(parts)


class FinalSlideTests(unittest.TestCase):
    def test_default_deck_is_26_slides_and_custom_subset_works(self):
        self.assertEqual(len(slides.KEEP_SLIDES), 26)
        for selected in (slides.KEEP_SLIDES, (1, 3, 18, 19, 20, 26)):
            with self.subTest(count=len(selected)), tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "slides.pptx"
                self.assertEqual(slides.main(selected_slides=selected, output_path=output), 0)
                self.assertEqual(len(Presentation(output).slides), len(selected))

    def test_invalid_selection_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "slides.pptx"
            for selected in ((), (1, 1), (2, 1), (0, 1), (27,)):
                with self.subTest(selected=selected):
                    with self.assertRaises(ValueError):
                        slides.main(selected_slides=selected, output_path=output)
                    self.assertFalse(output.exists())

    def test_full_26_slide_content_quality_and_consistency(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "slides_26.pptx"
            self.assertEqual(slides.main(output_path=output), 0)
            prs = Presentation(output)
            self.assertEqual(len(prs.slides), 26)

            all_text_parts = []
            notes_by_member = {m: 0 for m in TEAM_MEMBERS}

            for idx, slide in enumerate(prs.slides, 1):
                slide_text = _extract_slide_text(slide)
                all_text_parts.append(slide_text)

                for bad in FORBIDDEN_TOKENS:
                    self.assertNotIn(bad, slide_text, f"Phát hiện chuỗi cấm '{bad}' trên Slide {idx}")

                # Kiểm tra Speaker Notes và phân công 4 thành viên
                notes = slide.notes_slide.notes_text_frame.text.strip()
                self.assertTrue(notes, f"Slide {idx} thiếu Speaker Notes")
                for m in TEAM_MEMBERS:
                    if f"Trình bày: {m}" in notes:
                        notes_by_member[m] += 1

                # Kiểm tra tiêu đề các slide nội dung (3..25) <= 10 từ
                if 3 <= idx <= 25:
                    title_sh, _ = slides.find_title_and_body(slide)
                    self.assertIsNotNone(title_sh, f"Slide {idx} thiếu tiêu đề")
                    title_txt = title_sh.text_frame.text.strip()
                    words = [w for w in re.split(r"\s+", title_txt) if w and w not in ("—", "-", "–", "&")]
                    self.assertLessEqual(
                        len(words),
                        10,
                        f"Tiêu đề Slide {idx} vượt quá 10 từ ({len(words)}): '{title_txt}'",
                    )

            full_text = "\n".join(all_text_parts)
            full_lower = full_text.lower()
            for req in REQUIRED_METRICS:
                self.assertIn(req.lower(), full_lower, f"Thiếu số liệu/nội dung chuẩn '{req}' trong bộ 26 slide")

            # Đảm bảo 4/4 thành viên đều có phần trình bày cân đối (>= 5 slide/người)
            for member, count in notes_by_member.items():
                self.assertGreaterEqual(count, 5, f"Thành viên {member} chỉ có {count} slide trong Speaker Notes")


if __name__ == "__main__":
    unittest.main()
