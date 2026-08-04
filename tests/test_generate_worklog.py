import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from generate_worklog import WEB_HEADER, calculate_record, default_output_name, generate_records, write_csv


class GenerateWorklogTest(unittest.TestCase):
    def test_calculate_record_matches_java_formula(self):
        record = calculate_record(date(2026, 8, 3), "テスト太郎", 540, 1200, 480)
        self.assertEqual(record.overtime_minutes, 60)
        self.assertEqual(record.salary, 10800)
        self.assertEqual(record.overtime_pay, 300)
        self.assertEqual(record.total_pay, 11100)

    def test_month_generation_excludes_weekends(self):
        records = generate_records(2026, 8, "テスト太郎", 1350, attendance_rate=1.0, seed=1)
        self.assertTrue(records)
        self.assertTrue(all(record.work_date.month == 8 for record in records))
        self.assertTrue(all(record.work_date.weekday() < 5 for record in records))

    def test_same_seed_produces_same_records(self):
        self.assertEqual(generate_records(2026, 8, "テスト太郎", 1350, seed=99),
                         generate_records(2026, 8, "テスト太郎", 1350, seed=99))

    def test_cli_csv_has_no_header_and_six_columns(self):
        records = generate_records(2026, 8, "テスト太郎", 1350, attendance_rate=1.0, seed=1)
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "worklog.csv"
            count = write_csv(records, output, "utf-8")
            with output.open(encoding="utf-8", newline="") as csv_file:
                rows = list(csv.reader(csv_file))
        self.assertEqual(count, len(records))
        self.assertEqual(len(rows[0]), 6)

    def test_web_csv_has_header_and_nine_columns(self):
        record = calculate_record(date(2026, 8, 3), "テスト太郎", 540, 1350, 480)
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "attendance.csv"
            count = write_csv([record], output, "utf-8", "web", "09:00", 60)
            with output.open(encoding="utf-8", newline="") as csv_file:
                rows = list(csv.reader(csv_file))
        self.assertEqual(count, 1)
        self.assertEqual(rows[0], WEB_HEADER)
        self.assertEqual(len(rows[1]), 9)
        self.assertEqual(rows[1][2], "09:00")
        self.assertEqual(rows[1][3], "19:00")
        self.assertEqual(rows[1][8], "12487")

    def test_web_default_output_is_attendance_csv(self):
        self.assertEqual(default_output_name(2026, 8, "web"), "attendance.csv")

    def test_name_with_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_records(2026, 8, "姓,名", 1350)


if __name__ == "__main__":
    unittest.main()
