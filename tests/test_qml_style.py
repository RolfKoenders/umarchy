#!/usr/bin/env python3
"""Guards the QML against bare Color. Run: python3 tests/test_qml_style.py

Qt 6.12 ships its own QtQuick Color type, which shadows the shell's palette
singleton. A bare `Color.accent` is then undefined at runtime, and qmllint
does not report it.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

files = sorted(ROOT.glob("*.qml"))
failures = [] if files else ["no QML files found"]
for path in files:
    source = path.read_text(encoding="utf-8")
    for number, line in enumerate(source.splitlines(), start=1):
        if re.search(r"(?<![\w.])Color\.", line):
            failures.append(f"{path.name}:{number} uses bare Color; write Commons.Color")
    if "Commons.Color." in source and not re.search(r"(?m)^import qs\.Commons as Commons$", source):
        failures.append(f"{path.name} uses Commons.Color without `import qs.Commons as Commons`")

for failure in failures:
    print(f"FAIL {failure}")
if failures:
    sys.exit(1)
print(f"Color is qualified across {len(files)} QML files")
