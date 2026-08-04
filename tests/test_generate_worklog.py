import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from generate_worklog import calculate_record, generate_records, write_csv


class GenerateWorklogTest(unittest.TestCase):
    def test_calculate_record_matches_java_formula(self):
        record = calculate_record(
            work_date=date(2026, 8, 3),
            name="テスト太郎",
            work_minutes=540,
            hourly_wage=1200,
            contract_minutes=480,
        )

        self.assertEqual(record.overtime_minutes, 60)
        self.assertEqual(record.salary, 10800)
        self.assertEqual(record.overtime_pay, 300)

    def test_month_generation_excludes_weekends(self):
        records = generate_records(
            year=2026,
            month=8,
            name="テスト太郎",
            hourly_wage=1350,
            attendance_rate=1.0,
            seed=1,
        )

        self.assertTrue(records)
        self.assertTrue(all(record.work_date.month == 8 for record in records))
        self.assertTrue(all(record.work_date.weekday() < 5 for record in records))

    def test_same_seed_produces_same_records(self):
        first = generate_records(2026, 8, "テスト太郎", 1350, seed=99)
        second = generate_records(2026, 8, "テスト太郎", 1350, seed=99)

        self.assertEqual(first, second)

    def test_csv_has_no_header_and_six_columns(self):
        records = generate_records(
            2026,
            8,
            "テスト太郎",
            1350,
            attendance_rate=1.0,
            seed=1,
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "worklog.csv"
            count = write_csv(records, output, "utf-8")

            with output.open(encoding="utf-8", newline="") as csv_file:
                rows = list(csv.reader(csv_file))

        self.assertEqual(count, len(records))
        self.assertEqual(len(rows[0]), 6)
        self.assertNotEqual(rows[0][0], "date")

    def test_name_with_comma_is_rejected(self):
        with self.assertRaises(ValueError):
            generate_records(2026, 8, "姓,名", 1350)


if __name__ == "__main__":
    unittest.main()
