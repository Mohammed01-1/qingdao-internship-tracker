"""Tests for tracker.py - run with: python -m unittest discover tests"""

import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tracker


class TestTracker(unittest.TestCase):
    def setUp(self):
        self.conn = tracker.connect(":memory:")

    def tearDown(self):
        self.conn.close()

    def test_add_and_list(self):
        tracker.add_application(self.conn, "Haier", "AI Product Intern",
                                pay_per_day=110, status="applied")
        rows = tracker.list_applications(self.conn)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["company"], "Haier")
        self.assertEqual(rows[0]["city"], "Qingdao")  # default city

    def test_filter_by_status_and_city(self):
        tracker.add_application(self.conn, "Haier", "Testing Intern",
                                status="applied")
        tracker.add_application(self.conn, "Hisense", "AI Intern",
                                status="saved")
        tracker.add_application(self.conn, "Other", "Intern",
                                city="Beijing", status="applied")
        self.assertEqual(len(tracker.list_applications(self.conn, status="applied")), 2)
        self.assertEqual(len(tracker.list_applications(self.conn, city="Qingdao")), 2)

    def test_update_status(self):
        app_id = tracker.add_application(self.conn, "Haier", "AI Intern")
        self.assertTrue(tracker.update_status(self.conn, app_id, "interview"))
        self.assertEqual(tracker.list_applications(self.conn)[0]["status"],
                         "interview")
        self.assertFalse(tracker.update_status(self.conn, 999, "offer"))

    def test_invalid_status_rejected(self):
        with self.assertRaises(ValueError):
            tracker.add_application(self.conn, "X", "Y", status="hired")

    def test_stats_and_sample_data(self):
        self.assertEqual(tracker.load_sample_data(self.conn), 5)
        self.assertEqual(tracker.load_sample_data(self.conn), 0)  # only once
        s = tracker.stats(self.conn)
        self.assertEqual(s["total"], 5)
        self.assertEqual(s["by_status"]["applied"], 2)
        self.assertGreater(s["average_pay_per_day"], 0)

    def test_export_csv(self):
        tracker.load_sample_data(self.conn)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.csv")
            self.assertEqual(tracker.export_csv(self.conn, path), 5)
            with open(path, newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            self.assertEqual(rows[0][1], "company")
            self.assertEqual(len(rows), 6)  # header + 5 rows


if __name__ == "__main__":
    unittest.main()
