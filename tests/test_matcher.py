import unittest
from matcher import analyze, sponsorship_signal

class MatcherTests(unittest.TestCase):
    def test_overlap(self):
        data = analyze("recruiting, spreadsheets", "Recruitment, Excel, payroll")
        self.assertEqual(data["matched"], ["Recruitment", "Excel"])
        self.assertEqual(data["missing"], ["Payroll"])
        self.assertEqual(data["score"], 67)

    def test_no_supported_terms(self):
        self.assertIsNone(analyze("Experienced", "Baker needed")["score"])

    def test_word_boundary(self):
        self.assertEqual(analyze("SQL", "NoSQL developer")["recognized_requirements"], 0)

    def test_negative(self):
        self.assertEqual(sponsorship_signal("Visa sponsorship is not available.")["status"], "Negative wording")

    def test_negative_without(self):
        self.assertEqual(sponsorship_signal("Right to work without sponsorship.")["status"], "Negative wording")

    def test_positive(self):
        self.assertEqual(sponsorship_signal("Skilled worker sponsorship is available.")["status"], "Possible sponsorship")

    def test_conflict(self):
        self.assertEqual(sponsorship_signal("No sponsorship. Visa sponsorship is available for other roles.")["status"], "Conflicting wording")

    def test_unknown(self):
        self.assertEqual(sponsorship_signal("We are a licensed employer.")["status"], "Not stated")

    def test_empty(self):
        with self.assertRaises(ValueError):
            analyze("", "Excel")

    def test_non_string(self):
        with self.assertRaises(ValueError):
            analyze([], "Excel")

    def test_length(self):
        with self.assertRaises(ValueError):
            analyze("x"*100_001, "Excel")
