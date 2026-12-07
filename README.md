# TimeCard Test Data Generator

Javaで作成した「タイムカード・給与システム」の動作確認に使う、勤務テストデータ生成ツールです。

Pythonから1か月分または1年分の `worklog.csv` を自動生成します。大量の勤務データを手入力せずに、Java版の月間集計や過去月表示を確認できます。

## このツールを作った目的

タイムカード・給与システムでは、月間集計を確認するために複数日分の勤務記録が必要です。

手作業で何十件も登録する代わりに、Pythonでテスト用CSVを作成することで、次の確認を行いやすくしました。

- 1か月分の勤務データを読み込めるか
- 1年分のデータを扱えるか
- 実働時間や給与を正しく集計できるか
- 土日を除いた勤務データを作成できるか
- 同じ条件で同じテストデータを再現できるか

## Java版との役割分担

| リポジトリ | 使用言語 | 主な役割 |
|---|---|---|
| TimeCard-Payroll-System | Java | 勤怠登録、給与計算、月間集計、画面表示 |
| TimeCard-Test-Data-Generator | Python | Java版で使用するテスト勤務データの生成 |

Java本体とテストデータ作成ツールを別リポジトリに分けることで、それぞれの役割を説明しやすくしています。

## 主な機能

- 1か月分または1年分の勤務データを生成
- 通常は土日を除外
- 出勤率を指定して休日をランダムに作成
- 時給、氏名、所定労働時間を変更可能
- `seed` を指定して同じデータを再現
- UTF-8とCP932のCSV出力に対応
- 外部ライブラリを使わず、Python標準ライブラリだけで動作
- `unittest` とGitHub Actionsによる自動テスト

## 必要環境

- Python 3.10以上
- 外部ライブラリなし

Pythonのバージョンは、次のコマンドで確認できます。

```bash
python --version
```

Windowsで `python` が使用できない場合は、`py` コマンドを試してください。

```bash
py --version
```

## 使い方

### 1. リポジトリを取得

```bash
git clone https://github.com/YSK-do/TimeCard-Test-Data-Generator.git
cd TimeCard-Test-Data-Generator
```

### 2. 1か月分を生成

```bash
python generate_worklog.py --year 2026 --month 8
```

Windowsで `py` を使用する場合:

```bash
py generate_worklog.py --year 2026 --month 8
```

実行したフォルダに、次のファイルが作成されます。

```text
worklog_2026_08.csv
```

### 3. 1年分を生成

`--month` を省略すると、指定した年のデータをまとめて生成します。

```bash
python generate_worklog.py --year 2026
```

作成されるファイル:

```text
worklog_2026.csv
```

### 4. 条件を指定して生成

```bash
python generate_worklog.py \
  --year 2026 \
  --month 8 \
  --name "山田太郎" \
  --hourly-wage 1350 \
  --contract-minutes 480 \
  --attendance-rate 0.9 \
  --output worklog.csv
```

Windowsのコマンドプロンプトでは1行で実行できます。

```bat
py generate_worklog.py --year 2026 --month 8 --name "山田太郎" --hourly-wage 1350 --contract-minutes 480 --attendance-rate 0.9 --output worklog.csv
```

### 5. 文字化けする場合

Windows側のJavaでCSVが文字化けする場合は、CP932で出力します。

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
| `--contract-minutes` | 1日の所定労働時間（分） | 480 |
| `--attendance-rate` | 出勤率。0.0から1.0で指定 | 0.9 |
| `--include-weekends` | 土日も生成対象に含める | 無効 |
| `--seed` | 同じデータを再現するための番号 | 42 |
| `--output` | 出力するファイル名または保存先 | 自動設定 |
| `--encoding` | `utf-8` または `cp932` | utf-8 |

すべてのオプションは、次のコマンドでも確認できます。

```bash
python generate_worklog.py --help
```

## 生成するCSV形式

--format で出力形式を選べます。初期値の cli はCLI版の worklog.csv（見出しなし6列）、web はWeb版の data/attendance.csv（見出しあり9列）です。Web版の詳しい手順は WEB_TESTING.md を参照してください。

| 列 | 内容 | 例 |
|---:|---|---|
| 1 | 勤務日 | `2026-08-03` |
| 2 | 氏名 | `テスト太郎` |
| 3 | 実働時間（分） | `540` |
| 4 | 所定時間超過（分） | `60` |
| 5 | 基本給与 | `12150` |
| 6 | 割増分 | `337` |

```csv
2026-08-03,テスト太郎,540,60,12150,337
```

CSVには見出し行を付けていません。CLI版の既存CSV形式へそのまま合わせるためです。

## Java版で確認する手順

1. このツールでCSVを生成する
2. 出力ファイル名を `worklog.csv` にする
3. Java版プロジェクトの既存 `worklog.csv` をバックアップする
4. 生成したファイルへ置き換える
5. Java版を起動して月間集計を確認する

このツールが生成するデータは動作確認用です。実際の勤怠記録としては使用しません。

## テスト

次のコマンドで単体テストを実行できます。

```bash
python -m unittest discover -s tests -v
```

現在確認している内容:

- Java版と同じ給与計算式になること
- 月を指定した場合、その月のデータだけが生成されること
- 通常は土日が除外されること
- 同じ `seed` から同じ勤務データが生成されること
- CSVが見出しなしの6列になること（CLI版）
- Web版形式では見出しありの9列になること
- 氏名にカンマが含まれる場合はエラーになること

GitHubへプッシュしたときやプルリクエストを作成したときは、GitHub Actionsでもテストを実行します。

## フォルダ構成

```text
TimeCard-Test-Data-Generator/
├── generate_worklog.py
├── tests/
│   └── test_generate_worklog.py
├── sample_output/
│   └── worklog_2026_08.csv
├── .github/
│   └── workflows/
│       └── python-tests.yml
├── .gitignore
└── README.md
```

## この制作で学習したこと

- Pythonの関数とクラスの基本
- `argparse` を使ったコマンドライン引数
- `csv` モジュールを使ったファイル出力
- `datetime` と `calendar` を使った日付処理
- `random` と `seed` を使った再現可能なテストデータ生成
- 入力値の検証とエラー処理
- `unittest` を使った自動テスト
- GitHub Actionsを使った継続的なテスト
- JavaとPythonの役割を分けたリポジトリ設計

## 現在の完成範囲

このリポジトリは、初心者向けポートフォリオとして説明できる範囲に収めています。

現在は、次の範囲を完成とします。

- CSV形式の勤務テストデータ生成
- 1か月分と1年分の生成
- 生成条件のコマンドライン指定
- 単体テスト
- GitHub Actionsによる自動テスト

## 今後の改善候補

- 遅刻や早退が多い月など、生成パターンを選択できるようにする
- 複数人分の勤務データを生成する
- 欠勤、休日出勤、残業多めなどの条件を指定できるようにする
- Java版のAPIへテストデータを送信する
