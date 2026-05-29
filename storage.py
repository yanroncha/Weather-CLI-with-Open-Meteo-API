"""記録を JSON ファイル（notes.json）に読み書きするモジュール。

記録は JSON 配列として保持し、追記時は既存の配列を読み込んで
末尾に追加してから書き戻す。
"""

from __future__ import annotations

import json
from pathlib import Path

DEFAULT_PATH = Path("notes.json")


class StorageError(Exception):
    """記録ファイルの読み書きに失敗した場合に送出される。"""


def load_records(path: Path = DEFAULT_PATH) -> list[dict]:
    """記録ファイルを読み込んで記録のリストを返す。

    Args:
        path: 記録ファイルのパス。

    Returns:
        記録（dict）のリスト。ファイルが存在しない場合は空リスト。

    Raises:
        StorageError: ファイルが読めない、または JSON が不正な場合。
    """
    if not path.exists():
        return []

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"記録ファイルを読み込めません: {path} ({exc})") from exc

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise StorageError(
            f"記録ファイルの JSON が不正です: {path} ({exc})"
        ) from exc

    if not isinstance(data, list):
        raise StorageError(
            f"記録ファイルの形式が不正です（配列ではありません）: {path}"
        )
    return data


def append_record(record: dict, path: Path = DEFAULT_PATH) -> None:
    """記録を1件、記録ファイルの末尾に追記する。

    Args:
        record: 追記する記録。
        path: 記録ファイルのパス。

    Raises:
        StorageError: 既存ファイルの読み込み、または書き込みに失敗した場合。
    """
    records = load_records(path)
    records.append(record)

    try:
        path.write_text(
            json.dumps(records, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as exc:
        raise StorageError(f"記録ファイルを書き込めません: {path} ({exc})") from exc
