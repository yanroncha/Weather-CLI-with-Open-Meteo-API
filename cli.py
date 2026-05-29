"""天気メモ CLI。

サブコマンド:
    add <都市> <メモ>  指定都市の現在天気を取得し、メモと共に notes.json へ追記
    list               notes.json に保存された記録を一覧表示
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime

from storage import StorageError, append_record, load_records
from weather import WeatherError, get_city_weather


def cmd_add(city: str, note: str) -> int:
    """都市の現在天気を取得し、メモと共に記録へ追記する。

    Args:
        city: 都市名。
        note: 記録するメモ。

    Returns:
        プロセスの終了コード（成功: 0、失敗: 1）。
    """
    try:
        location, weather = get_city_weather(city)
    except WeatherError as exc:
        print(f"天気の取得に失敗しました: {exc}", file=sys.stderr)
        return 1

    record = {
        "added_at": datetime.now().isoformat(timespec="seconds"),
        "city": location.name,
        "country": location.country,
        "temperature_c": weather.temperature_c,
        "weather": weather.description,
        "note": note,
    }

    try:
        append_record(record)
    except StorageError as exc:
        print(f"記録の保存に失敗しました: {exc}", file=sys.stderr)
        return 1

    print(
        f"保存しました: {record['city']} "
        f"{record['temperature_c']}°C / {record['weather']} — {note}"
    )
    return 0


def cmd_list() -> int:
    """保存された記録を一覧表示する。

    Returns:
        プロセスの終了コード（成功: 0、失敗: 1）。
    """
    try:
        records = load_records()
    except StorageError as exc:
        print(f"記録の読み込みに失敗しました: {exc}", file=sys.stderr)
        return 1

    if not records:
        print("記録はまだありません。")
        return 0

    for i, rec in enumerate(records, start=1):
        added_at = rec.get("added_at", "?")
        city = rec.get("city", "?")
        temp = rec.get("temperature_c", "?")
        weather = rec.get("weather", "?")
        note = rec.get("note", "")
        print(f"{i}. [{added_at}] {city} {temp}°C / {weather} — {note}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """CLI の引数パーサを構築する。

    Returns:
        構築済みの :class:`argparse.ArgumentParser`。
    """
    parser = argparse.ArgumentParser(
        prog="weather-notes",
        description="都市の現在天気をメモと共に記録する CLI。",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add_parser = sub.add_parser("add", help="天気を取得してメモを追記する")
    add_parser.add_argument("city", help="都市名（例: Tokyo）")
    add_parser.add_argument("note", help="記録するメモ")

    sub.add_parser("list", help="保存された記録を一覧表示する")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI のエントリポイント。

    Args:
        argv: コマンドライン引数（省略時は :data:`sys.argv` を使用）。

    Returns:
        プロセスの終了コード。
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "add":
        return cmd_add(args.city, args.note)
    if args.command == "list":
        return cmd_list()

    parser.error(f"未知のコマンド: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
