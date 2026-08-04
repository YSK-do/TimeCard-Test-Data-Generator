"""勤怠・給与システム用のテストCSVを生成するツール。"""

from __future__ import annotations

import argparse
import calendar
import csv
import random
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable

OVERTIME_RATE = 0.25


@dataclass(frozen=True)
class WorkRecord:
    """Java版のWorkRecordと同じ6項目を表す。"""

    work_date: date
    name: str
    work_minutes: int
    overtime_minutes: int
    salary: int
    overtime_pay: int

    def to_row(self) -> list[str]:
        return [
            self.work_date.isoformat(),
            self.name,
            str(self.work_minutes),
            str(self.overtime_minutes),
            str(self.salary),
            str(self.overtime_pay),
        ]


def validate_arguments(
    year: int,
    month: int | None,
    name: str,
    hourly_wage: int,
    contract_minutes: int,
    attendance_rate: float,
) -> None:
    """コマンドライン引数の不正値を早めに検出する。"""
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


def iter_target_dates(year: int, month: int | None) -> Iterable[date]:
    """指定月、または指定年に含まれる日付を順番に返す。"""
    months = [month] if month is not None else range(1, 13)
    for target_month in months:
        last_day = calendar.monthrange(year, target_month)[1]
        for day in range(1, last_day + 1):
            yield date(year, target_month, day)


def calculate_record(
    work_date: date,
    name: str,
    work_minutes: int,
    hourly_wage: int,
    contract_minutes: int,
) -> WorkRecord:
    """Java版PayrollServiceと同じ計算式で1日分を作る。"""
    overtime_minutes = max(0, work_minutes - contract_minutes)
    salary = work_minutes * hourly_wage // 60
    overtime_pay = int(hourly_wage * OVERTIME_RATE * overtime_minutes / 60)

    return WorkRecord(
        work_date=work_date,
        name=name,
        work_minutes=work_minutes,
        overtime_minutes=overtime_minutes,
        salary=salary,
        overtime_pay=overtime_pay,
    )


def generate_records(
    year: int,
    month: int | None,
    name: str,
    hourly_wage: int,
    contract_minutes: int = 480,
    attendance_rate: float = 0.9,
    include_weekends: bool = False,
    seed: int | None = None,
) -> list[WorkRecord]:
    """条件に合う1か月分または1年分の勤務データを生成する。"""
    validate_arguments(
        year,
        month,
        name,
        hourly_wage,
        contract_minutes,
        attendance_rate,
    )

    rng = random.Random(seed)
    work_patterns = [360, 420, 450, 480, 480, 480, 510, 540, 570, 600]
    records: list[WorkRecord] = []

    for target_date in iter_target_dates(year, month):
        is_weekend = target_date.weekday() >= 5
        if is_weekend and not include_weekends:
            continue
        if rng.random() > attendance_rate:
            continue

        work_minutes = rng.choice(work_patterns)
        records.append(
            calculate_record(
                work_date=target_date,
                name=name,
                work_minutes=work_minutes,
                hourly_wage=hourly_wage,
                contract_minutes=contract_minutes,
            )
        )

    return records


def write_csv(records: Iterable[WorkRecord], output: Path, encoding: str) -> int:
    """Java版が読める、見出しなしのCSVとして保存する。"""
    output.parent.mkdir(parents=True, exist_ok=True)
    record_list = list(records)

    with output.open("w", newline="", encoding=encoding) as csv_file:
        writer = csv.writer(csv_file, lineterminator="\n")
        writer.writerows(record.to_row() for record in record_list)

    return len(record_list)


def default_output_name(year: int, month: int | None) -> str:
    if month is None:
        return f"worklog_{year}.csv"
    return f"worklog_{year}_{month:02d}.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="タイムカード・給与システム用のテスト勤務データを生成します。"
    )
    parser.add_argument("--year", type=int, required=True, help="対象年（例: 2026）")
    parser.add_argument(
        "--month",
        type=int,
        help="対象月。省略すると1年分を生成します（例: 8）",
    )
    parser.add_argument("--name", default="テスト太郎", help="勤務者名")
    parser.add_argument("--hourly-wage", type=int, default=1350, help="時給")
    parser.add_argument(
        "--contract-minutes",
        type=int,
        default=480,
        help="1日の所定労働時間（分）",
    )
    parser.add_argument(
        "--attendance-rate",
        type=float,
        default=0.9,
        help="出勤率（0.0～1.0）",
    )
    parser.add_argument(
        "--include-weekends",
        action="store_true",
        help="土日も生成対象に含める",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="乱数の種。同じ値なら同じデータになります",
    )
    parser.add_argument("--output", type=Path, help="出力先CSVファイル")
    parser.add_argument(
        "--encoding",
        choices=("utf-8", "cp932"),
        default="utf-8",
        help="CSV文字コード。Windows版Javaではcp932が必要な場合があります",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    output = args.output or Path(default_output_name(args.year, args.month))

    try:
        records = generate_records(
            year=args.year,
            month=args.month,
            name=args.name,
            hourly_wage=args.hourly_wage,
            contract_minutes=args.contract_minutes,
            attendance_rate=args.attendance_rate,
            include_weekends=args.include_weekends,
            seed=args.seed,
        )
        count = write_csv(records, output, args.encoding)
    except (ValueError, LookupError, OSError) as error:
        parser.error(str(error))

    print(f"{count}仰の勤務データを生成しました: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
