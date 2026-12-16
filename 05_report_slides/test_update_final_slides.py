import sys
import tempfile
import unittest
from pathlib import Path

from pptx import Presentation

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import update_final_slides as slides


class FinalSlideTests(unittest.TestCase):
    def test_short_and_full_decks_keep_the_expected_slides(self):
        for selected in (slides.KEEP_SLIDES, tuple(range(1, 27))):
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


if __name__ == "__main__":
    unittest.main()
