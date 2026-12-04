"""Small deterministic tests for the Problem A preprocessing and scorer."""
import unittest
import pandas as pd

from src.normalization import clean_text, clean_identifier, parse_year, normalize_frame
from src.scoring import score_pair

class PipelineTests(unittest.TestCase):
    def test_name_normalization(self):
        self.assertEqual(clean_text("  A&B  GmbH. "), "a and b gmbh")

    def test_identifier_normalization(self):
        self.assertEqual(clean_identifier("AB-123 45"), "ab12345")

    def test_mixed_date_formats(self):
        self.assertEqual(parse_year("21 Jun 1956"), "1956")
        self.assertEqual(parse_year("1957"), "1957")
        self.assertEqual(parse_year(""), "")

    def test_missing_fields_are_ignored(self):
        frame = pd.DataFrame([{
            "record_id": "A000001", "name": "Example Holdings Ltd",
            "jurisdiction": "", "city": "", "address_line": "",
            "incorporated": "1957", "registry_ref": ""
        }])
        row = normalize_frame(frame).iloc[0]
        score, count, evidence = score_pair(row, row)
        self.assertEqual(score, 1.0)
        self.assertEqual(count, 2)
        self.assertNotIn("city", evidence)

if __name__ == "__main__":
    unittest.main()
