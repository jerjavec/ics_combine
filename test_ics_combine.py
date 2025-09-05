import unittest
from ics_combine import extract_vevents

class TestExtractVevents(unittest.TestCase):
    def test_single_vevent(self):
        ics = """BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Test Event\nEND:VEVENT\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 1)
        self.assertIn("SUMMARY:Test Event", vevents[0])

    def test_multiple_vevents(self):
        ics = """BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Event 1\nEND:VEVENT\nBEGIN:VEVENT\nSUMMARY:Event 2\nEND:VEVENT\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 2)
        self.assertIn("SUMMARY:Event 1", vevents[0])
        self.assertIn("SUMMARY:Event 2", vevents[1])

    def test_no_vevent(self):
        ics = """BEGIN:VCALENDAR\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 0)

    def test_malformed_vevent(self):
        ics = """BEGIN:VCALENDAR\nBEGIN:VEVENT\nSUMMARY:Bad Event\nEND:VCALENDAR"""
        vevents = extract_vevents(ics)
        self.assertEqual(len(vevents), 0)

if __name__ == "__main__":
    unittest.main()
