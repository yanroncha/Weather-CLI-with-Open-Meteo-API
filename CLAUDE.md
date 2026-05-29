# CLAUDE.md

Open-Meteo API を使って都市の天気を取得し、メモと一緒に JSON に保存する Python CLI アプリ。

## 開発方針

- **Python 3.11** を対象とし、標準ライブラリを中心に実装する。
- **HTTP 通信は `requests` を使用する**（標準ライブラリの urllib ではなく）。
- **型ヒント必須**。すべての関数・メソッドの引数と戻り値に型注釈を付ける。
- **関数には docstring を書く**。何をするか、引数・戻り値・送出しうる例外を簡潔に記述する。
- **エラーは握りつぶさない**。例外を握りつぶしたり裸の `except:` で握りつぶさず、明示的に処理する。
  - 想定される失敗（都市が見つからない、通信失敗、API エラー）は専用の例外にラップする。
  - 例外処理はシステム境界（ネットワーク呼び出し・ファイル I/O・CLI 入力）でのみ行う。

## 構成（予定）

```
weather_cli/
├── __main__.py   # python -m weather_cli のエントリ
├── cli.py        # argparse 定義・サブコマンド振り分け
├── api.py        # Open-Meteo ジオコーディング + 予報取得
└── storage.py    # weather_log.json の読み込み・追記
```

## コマンド

- 依存インストール: `pip install -r requirements.txt`
- 実行: `python -m weather_cli fetch <city> [--note "メモ"]`
- 一覧: `python -m weather_cli list`
