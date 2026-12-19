import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from populate_report_docx import DOCX_PATH, SectionBuilder, format_cover_pages, verify_docx_toc_integrity


class ReportLayoutTests(unittest.TestCase):
    def test_table_cells_do_not_inherit_body_paragraph_indentation(self):
        doc = Document()
        doc.styles["Normal"].paragraph_format.first_line_indent = Pt(30)
        table = SectionBuilder(doc).add_table(
            "Bảng 1.1: Test", ["Tên", "Số"], [["E_05", "27,81"]], [1.0, 1.0]
        )
        for row in table.rows:
            for cell in row.cells:
                formatting = cell.paragraphs[0].paragraph_format
                self.assertEqual(formatting.first_line_indent.pt, 0)
                self.assertEqual(formatting.left_indent.pt, 0)
                self.assertEqual(formatting.right_indent.pt, 0)

    def test_cover_formatting_only_changes_first_two_sections(self):
        doc = Document()
        for _ in range(2):
            doc.add_paragraph()
            doc.add_paragraph("XÂY DỰNG PIPELINE thử")
            doc.add_paragraph("Building a Distributed test")
            doc.add_section(WD_SECTION.NEW_PAGE)
        later = doc.add_paragraph("Building a Distributed later")
        format_cover_pages(doc)
        titles = [p for p in doc.paragraphs if p.text.startswith("Building a Distributed")]
        self.assertEqual([p.runs[0].font.size.pt for p in titles[:2]], [12, 12])
        self.assertIsNone(later.runs[0].font.size)

    def test_missing_cover_layout_fails_explicitly(self):
        with self.assertRaisesRegex(RuntimeError, "hai trang bìa"):
            format_cover_pages(Document())

    def test_verify_docx_toc_integrity_detects_bookmark_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.docx"
            with zipfile.ZipFile(bad, "w") as zf:
                zf.writestr(
                    "word/document.xml",
                    "<w:document><w:body><w:p><w:instrText>PAGEREF _Toc123</w:instrText>"
                    "<w:t>Error! Bookmark not defined.</w:t></w:p></w:body></w:document>",
                )
            with self.assertRaisesRegex(RuntimeError, "lỗi Mục lục/Bookmark"):
                verify_docx_toc_integrity(bad)

            good = Path(tmp) / "good.docx"
            with zipfile.ZipFile(good, "w") as zf:
                zf.writestr(
                    "word/document.xml",
                    '<w:document><w:body><w:p><w:bookmarkStart w:name="_Toc123"/>'
                    "<w:instrText>PAGEREF _Toc123</w:instrText><w:t>12</w:t></w:p></w:body></w:document>",
                )
            stats = verify_docx_toc_integrity(good)
            self.assertEqual(stats["bookmark_errors"], 0)
            self.assertEqual(stats["missing_toc_bookmarks"], 0)
            self.assertEqual(stats["defined_toc_bookmarks"], 1)

    def test_generated_report_has_zero_toc_bookmark_errors(self):
        if DOCX_PATH.exists():
            stats = verify_docx_toc_integrity(DOCX_PATH)
            self.assertEqual(stats["bookmark_errors"], 0)
            self.assertEqual(stats["ref_errors"], 0)
            self.assertEqual(stats["missing_toc_bookmarks"], 0)
            self.assertGreaterEqual(stats["defined_toc_bookmarks"], 40)

    def test_equation_code_and_figure_caption_reset_first_line_indent(self):
        doc = Document()
        doc.styles["Normal"].paragraph_format.first_line_indent = Pt(30)
        builder = SectionBuilder(doc)
        p_eq = builder.add_equation("T_{stage} = T_{read}^{(p)}", "(2.2)")
        p_code = builder.add_code_block('df_vec = df.withColumn("window_vec", F.collect_list("speed").over(w))')
        p_cap = builder.add_figure(Path("nonexistent.png"), "Hình 1.1: Test")
        for p in (p_eq, p_code, p_cap):
            self.assertEqual(p.paragraph_format.first_line_indent.pt, 0)
        self.assertNotIn("_{", p_eq.text)
        self.assertNotIn("^{", p_eq.text)
        self.assertTrue(any(r.font.subscript for r in p_eq.runs))
        self.assertTrue(any(r.font.superscript for r in p_eq.runs))

    def test_table_rows_have_cant_split_and_repeat_header(self):
        doc = Document()
        table = SectionBuilder(doc).add_table(
            "Bảng 1.1: Test", ["Cột A", "Cột B"], [["1", "2"], ["3", "4"]], [1.5, 1.5]
        )
        self.assertIn("tblHeader", table.rows[0]._tr.xml)
        for row in table.rows:
            self.assertIn("cantSplit", row._tr.xml)

    def test_generated_report_has_no_raw_math_or_double_colon_dashboard(self):
        if not DOCX_PATH.exists():
            return
        doc = Document(str(DOCX_PATH))
        full_text = "\n".join(p.text for p in doc.paragraphs)
        for token in ("T_stage", "M_max", "Fence_low", "P_cand", "D_O", "_{", "^(", "Dashboard:"):
            self.assertNotIn(token, full_text, f"Phát hiện chuỗi chưa chuẩn hóa trong báo cáo: {token}")


if __name__ == "__main__":
    unittest.main()
