# Web版をテストする方法

`TimeCard-Payroll-System` のWeb版で使う `data/attendance.csv` を生成できます。

## 生成コマンド

```bash
python generate_worklog.py --year 2026 --month 8 --format web
```

Windowsで `py` を使う場合:

```powershell
py generate_worklog.py --year 2026 --month 8 --format web
```

初期設定では、次のファイルが作成されます。

```text
attendance.csv
```

## 出勤時刻と休憩時間を変更する

```bash
python generate_worklog.py \
  --year 2026 \
  --month 8 \
  --format web \
  --start-time 08:30 \
  --break-minutes 45
```

退勤時刻は、次の式で自動計算します。

```text
退勤時刻 = 出勤時刻 + 実働時間 + 休憩時間
```

## Web版へ配置する

1. 生成した `attendance.csv` を確認する
2. `TimeCard-Payroll-System/data/attendance.csv` をバックアップする
3. 生成したファイルへ置き換える
4. Web版を起動する
5. 基本設定の氏名を、生成時の `--name` と同じにする
6. 月間集計と日別詳細を確認する

## Web版CSV形式

```csv
employeeName,workDate,startTime,endTime,workMinutes,overtimeMinutes,basePay,overtimePay,totalPay
テスト太郎,2026-08-03,09:00,19:00,540,60,12150,337,12487
```

従来のCLI版CSVを生成するときは、`--format` を省略するか `--format cli` を指定します。
