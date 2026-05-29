"""天気メモ CLI のエントリポイント。

使い方:
    python app.py add <都市> <メモ>
    python app.py list
"""

from __future__ import annotations

import sys

from cli import main

if __name__ == "__main__":
    sys.exit(main())
