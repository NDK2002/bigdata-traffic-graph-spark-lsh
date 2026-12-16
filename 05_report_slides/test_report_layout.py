import sys
import unittest
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.shared import Pt

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from populate_report_docx import SectionBuilder, format_cover_pages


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


if __name__ == "__main__":
    unittest.main()
