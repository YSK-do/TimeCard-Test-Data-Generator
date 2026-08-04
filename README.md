# TimeCard Test Data Generator

Javaで作成した「タイムカード・給与システム」の動作確認用に、Pythonで勤務データを自動生成するツールです。

1か月分または1年分の `worklog.csv` を作成できるため、月間集計や過去データ表示を手入力せずに確認できます。

## このリポジトリを分ける理由

- Java側は勤怠登録・給与計算を担当する
- Python側はテストデータ作成を担当する
- 2つの言語の役割を説明しやすい
- Java本体へ不要なPythonコードを混在させずに済む

## 生成するCSV形式

Java版 `WorkRecord` に合わせた、見出しなしの6列です。

```text
日付,氏名,実働時間（分）,所定時間超過（分）,基本給与,割増分
```

例:

```csv
2026-08-03,テスト太郎,540,60,12150,337
```

> 現在のJava版 `PayrollService` と同じく、所定労働時間を超えた分を `overtimeMinutes` として計算します。

## 必要環境

- Python 3.10以上
- 外部ライブラリなし

## 使い方

### 1か月分を生成

```bash
python generate_worklog.py --year 2026 --month 8
```

`worklog_2026_08.csv` が作成されます。

### 1年分を生成

```bash
python generate_worklog.py --year 2026
```

`worklog_2026.csv` が作成されます。

### 氏名・時給・出力先を指定

```bash
python generate_worklog.py \
  --year 2026 \
  --month 8 \
  --name "山田太郎" \
  --hourly-wage 1350 \
  --output worklog.csv
```

### WindowsのJavaで文字化けする場合

```bash
python generate_worklog.py --year 2026 --month 8 --encoding cp932
```

## 主なオプション

| オプション | 内容 | 初期値 |
|---|---|---:|
| `--year` | 対象年 | 必須 |
| `--month` | 対象月。省略時は1年分 | 省略 |
| `--name` | 勤務者名 | テスト太郎 |
| `--hourly-wage` | 時給 | 1350 |
| `--contract-minutes` | 所定労働時間（分） | 480 |
| `--attendance-rate` | 出勤率（0.0～1.0） | 0.9 |
| `--include-weekends` | 土日も生成する | 無効 |
| `--seed` | 同じデータを再現する番号 | 42 |
| `--encoding` | `utf-8` または `cp932` | utf-8 |

## テスト

```bash
python -m unittest discover -s tests -v
```

確認している内容:

- Java版と同じ給与計算式になること
- 月指定時に対象月だけ生成されること
- 通常は土日を除外すること
- 同じ乱数の種で同じデータになること
- CSVが見出しなしの6列になること

## Java版で試す手順

1. このツールでCSVを生成する
2. 生成ファイル名を `worklog.csv` にする
3. Java版プロジェクトの `worklog.csv` と置き換える
4. 月間集計を表示して結果を確認する

既存の `worklog.csv` は、置き換える前にバックアップしてください。

## フォルダ構成

```text
TimeCard-Test-Data-Generator/
├── generate_worklog.py
├── tests/
│   └── test_generate_worklog.py
├── sample_output/
│   └── worklog_2026_08.csv
├── .github/workflows/
│   └── python-tests.yml
├── .gitignore
└── README.md
```

## 今後の改善候補

- 遅刻・早退が多い月など、生成パターンを選べるようにする
- 複数人分のデータを生成する
- Java版のAPIへテストデータを送信する

最初の完成範囲では、CSV生成と自動テストまでに留めます。
