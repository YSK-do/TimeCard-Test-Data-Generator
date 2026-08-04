"""勤怠・給与システム用のテストCSVを生成するツール。"""

from __future__ import annotations

import argparse
import calendar
import csv
import random
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable

OVERTIME_RATE = 0.25
WEB_HEADER = [
    "employeeName", "workDate", "startTime", "endTime", "workMinutes",
    "overtimeMinutes", "basePay", "overtimePay", "totalPay",
]


@dataclass(frozen=True)
class WorkRecord:
    work_date: date
    name: str
    work_minutes: int
    overtime_minutes: int
    salary: int
    overtime_pay: int

    @property
    def total_pay(self) -> int:
        return self.salary + self.overtime_pay

    def to_cli_row(self) -> list[str]:
        return [self.work_date.isoformat(), self.name, str(self.work_minutes),
                str(self.overtime_minutes), str(self.salary), str(self.overtime_pay)]

    def to_web_row(self, start_time: str, break_minutes: int) -> list[str]:
        start = datetime.strptime(start_time, "%H:%M")
        end = start + timedelta(minutes=self.work_minutes + break_minutes)
        if end.date() != start.date():
            raise ValueError("Web版の退勤時刻が翌日になる条件は指定できません。")
        return [self.name, self.work_date.isoformat(), start.strftime("%H:%M"),
                end.strftime("%H:%M"), str(self.work_minutes),
                str(self.overtime_minutes), str(self.salary),
                str(self.overtime_pay), str(self.total_pay)]


def validate_arguments(year: int, month: int | None, name: str, hourly_wage: int,
                       contract_minutes: int, attendance_rate: float,
                       start_time: str = "09:00", break_minutes: int = 60) -> None:
    if year < 2000 or year > 2100:
        raise ValueError("年は2000～2100で指定してください。")
    if month is not None and month not in range(1, 13):
        raise ValueError("月は1～12で指定してください。")
    if not name.strip():
        raise ValueError("氏名を入力してください。")
    if "," in name or "\n" in name or "\r" in name:
        raise ValueError("氏名にカンマや改行は使用できません。")
    if hourly_wage <= 0:
        raise ValueError("時給は1円以上で指定してください。")
    if contract_minutes <= 0:
        raise ValueError("所定労働時間は1分以上で指定してください。")
    if not 0.0 <= attendance_rate <= 1.0:
        raise ValueError("出勤率は0.0～1.0で指定してください。")
    if break_minutes < 0:
        raise ValueError("休憩時間は0分以上で指定してください。")
    try:
        datetime.strptime(start_time, "%H:%M")
    except ValueError as error:
        raise ValueError("出勤時刻はHH:MM形式で指定してください。") from error


def iter_target_dates(year: int, month: int | None) -> Iterable[date]:
    months = [month] if month is not None else range(1, 13)
    for target_month in months:
        for day in range(1, calendar.monthrange(year, target_month)[1] + 1):
            yield date(year, target_month, day)


def calculate_record(work_date: date, name: str, work_minutes: int,
                     hourly_wage: int, contract_minutes: int) -> WorkRecord:
    overtime_minutes = max(0, work_minutes - contract_minutes)
    salary = work_minutes * hourly_wage // 60
    overtime_pay = int(hourly_wage * OVERTIME_RATE * overtime_minutes / 60)
    return WorkRecord(work_date, name, work_minutes, overtime_minutes, salary, overtime_pay)


def generate_records(year: int, month: int | None, name: str, hourly_wage: int,
                     contract_minutes: int = 480, attendance_rate: float = 0.9,
                     include_weekends: bool = False, seed: int | None = None) -> list[WorkRecord]:
    validate_arguments(year, month, name, hourly_wage, contract_minutes, attendance_rate)
    rng = random.Random(seed)
    work_patterns = [360, 420, 450, 480, 480, 480, 510, 540, 570, 600]
    records: list[WorkRecord] = []
    for target_date in iter_target_dates(year, month):
        if target_date.weekday() >= 5 and not include_weekends:
            continue
        if rng.random() > attendance_rate:
            continue
        records.append(calculate_record(target_date, name, rng.choice(work_patterns),
                                        hourly_wage, contract_minutes))
    return records


def write_csv(records: Iterable[WorkRecord], output: Path, encoding: str,
              output_format: str = "cli", start_time: str = "09:00",
              break_minutes: int = 60) -> int:
    validate_arguments(2000, 1, "test", 1, 1, 1.0, start_time, break_minutes)
    output.parent.mkdir(parents=True, exist_ok=True)
    record_list = list(records)
    with output.open("w", newline="", encoding=encoding) as csv_file:
        writer = csv.writer(csv_file, lineterminator="\n")
        if output_format == "web":
            writer.writerow(WEB_HEADER)
            writer.writerows(record.to_web_row(start_time, break_minutes) for record in record_list)
        else:
            writer.writerows(record.to_cli_row() for record in record_list)
    return len(record_list)


def default_output_name(year: int, month: int | None, output_format: str = "cli") -> str:
    if output_format == "web":
        return "attendance.csv"
    return f"worklog_{year}.csv" if month is None else f"worklog_{year}_{month:02d}.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="タイムカード・給与システム用のテスト勤務データを生成します。")
    parser.add_argument("--year", type=int, required=True, help="対象年（例: 2026）")
    parser.add_argument("--month", type=int, help="対象月。省略すると1年分を生成します（例: 8）")
    parser.add_argument("--name", default="テスト太郎", help="勤務者名")
    parser.add_argument("--hourly-wage", type=int, default=1350, help="時給")
    parser.add_argument("--contract-minutes", type=int, default=480, help="1日の所定労働時間（分）")
    parser.add_argument("--attendance-rate", type=float, default=0.9, help="出勤率（0.0～1.0）")
    parser.add_argument("--include-weekends", action="store_true", help="土日も生成対象に含める")
    parser.add_argument("--seed", type=int, default=42, help="乱数の種。同じ値なら同じデータになります")
    parser.add_argument("--format", choices=("cli", "web"), default="cli",
                        dest="output_format", help="出力形式。cliは従来形式、webはWeb版形式")
    parser.add_argument("--start-time", default="09:00", help="Web版で使用する出勤時刻（HH:MM）")
    parser.add_argument("--break-minutes", type=int, default=60,
                        help="Web版で退勤時刻を計算する休憩時間（分）")
    parser.add_argument("--output", type=Path, help="出力先CSVファイル")
    parser.add_argument("--encoding", choices=("utf-8", "cp932"), default="utf-8",
                        help="CSV文字コード")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    output = args.output or Path(default_output_name(args.year, args.month, args.output_format))
    try:
        validate_arguments(args.year, args.month, args.name, args.hourly_wage,
                           args.contract_minutes, args.attendance_rate,
                           args.start_time, args.break_minutes)
        records = generate_records(args.year, args.month, args.name, args.hourly_wage,
                                   args.contract_minutes, args.attendance_rate,
                                   args.include_weekends, args.seed)
        count = write_csv(records, output, args.encoding, args.output_format,
                          args.start_time, args.break_minutes)
    except (ValueError, LookupError, OSError) as error:
        parser.error(str(error))
    print(f"{count}件の勤務データを生成しました: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
