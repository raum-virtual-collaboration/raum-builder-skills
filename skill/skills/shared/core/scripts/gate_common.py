"""Shared helpers of the public check scripts (stdlib only, Python 3.9+): RAUM_MODE.md reader/writer,
status line, report file. Not a gate itself. The public scripts import only this file.

Exit codes of every gate script: 0 PASS, 1 FAIL, 2 unusable or empty input (counts as FAIL: an empty
check is never green), 3 REVIEW (no failure, but a criterion that is still an open user decision,
e.g. the platform list is not yet known).
"""
import datetime
import re
import sys
from pathlib import Path

PASS, FAIL, UNUSABLE, REVIEW = 0, 1, 2, 3
MODE_LINE = re.compile(r"^([^\W\d_][\w\-]*):[ \t]*(.*?)[ \t]*$")


def utf8_stdout():
    """Reports carry umlauts and section signs; a Windows console would print them in its ANSI code page."""
    if (getattr(sys.stdout, "encoding", None) or "").lower().replace("-", "") != "utf8" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


utf8_stdout()


def parse_mode(text):
    """RAUM_MODE.md is one 'Key: value' per line; returns {key: value}."""
    mode = {}
    for line in text.lstrip("\ufeff").splitlines():
        match = MODE_LINE.match(line)
        if match:
            mode.setdefault(match.group(1), match.group(2))
    return mode


def set_mode_value(path, key, value):
    """Replace the line 'key: ...' in RAUM_MODE.md or append it; creates the file if missing."""
    path = Path(path)
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else []
    new = "%s: %s" % (key, value)
    for index, line in enumerate(lines):
        match = MODE_LINE.match(line)
        if match and match.group(1) == key:
            lines[index] = new
            break
    else:
        lines.append(new)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")



def finish(name, errors, reviews=(), logs=None, lines=()):
    """Print the report (summary lines, FEHLER, REVIEW, final STATUS line), write it to
    <logs>/<name>.txt if a logs folder is given, and return the exit code."""
    out = list(lines) + ["FEHLER: " + e for e in errors] + ["REVIEW: " + r for r in reviews]
    code = FAIL if errors else REVIEW if reviews else PASS
    out.append("STATUS: " + {PASS: "PASS", FAIL: "FAIL", REVIEW: "REVIEW"}[code])
    print("\n".join(out))
    if logs:
        folder = Path(logs)
        folder.mkdir(parents=True, exist_ok=True)
        header = "# %s %s\n" % (name, datetime.date.today().isoformat())
        (folder / (name + ".txt")).write_text(header + "\n".join(out) + "\n", encoding="utf-8")
    return code


def unusable(name, reason, logs=None):
    """Report an unusable or empty input (exit code 2)."""
    finish(name, [reason], logs=logs)
    return UNUSABLE
