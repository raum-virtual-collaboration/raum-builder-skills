"""Search the README of the SDK actually used before anyone writes "SDK gap" or "not possible".

  python3 sdk_capability_grep.py <SDK folder> "highscore" "ride area" [--date 2026-10-02] [--rows 6]

The README is <SDK folder>/README.md (or Assets/_RAUM/SDK/README.md below it). The README is English: search the
English term, the component name (README 3.2) and the words of the goal (README 3.1); a German term proves nothing.
Per term the output is one pasteable line plus the README lines that matched, so the reader sees WHAT matched:
  SDK-GREP: sdk=sha256:<12 hex of README> readme=<section of first hit or none> terms=<term> hits=<n> date=<YYYY-MM-DD>
    Z<line> #<nearest anchor> (<section>): <the README line>
The matched lines are context, not proof. A gap row in the checklist needs the SDK-GREP line AND a verbatim README
sentence that names the limit and contains the term, written as: README-Grenze: "<sentence>" (the sentence is
checked against the README). A hit that documents a feature means the SDK covers it; hits=0 alone never proves a gap.
Exit 0 always when the README was found (hits=0 is a legitimate result), 2 if it was not.
"""
import argparse
import datetime
import hashlib
import re
import sys
from pathlib import Path

# "## 4.", "### 4.17", and the appendices "## A.", "## B.", "### B.1"; a heading without a number keeps the section
HEADING = re.compile(r"^#{2,4}\s+(\d+(?:\.\d+)*|[A-Z](?:\.\d+)+|[A-Z](?=\.))")
ANCHOR = re.compile(r'<a id="([A-Za-z0-9_-]+)">')  # the reading help quotes `<a id="…">` as prose: not an anchor
MAX_ROW_CHARS = 300


def find_readme(sdk):
    for candidate in (sdk / "README.md", sdk / "Assets" / "_RAUM" / "SDK" / "README.md"):
        if candidate.is_file():
            return candidate
    return None


def with_context(lines, index):
    """The hit line; a wrapped prose line is joined with its neighbours, so a sentence that breaks across lines can be quoted whole."""
    line = lines[index].strip()
    if line.startswith(("|", "#", "<a ")):
        return line
    parts = [line]
    if index > 0 and lines[index - 1].strip() and not lines[index - 1].lstrip().startswith(("|", "#", "<a ")):
        parts.insert(0, lines[index - 1].strip())
    if index + 1 < len(lines) and lines[index + 1].strip() and not lines[index + 1].lstrip().startswith(("|", "#", "<a ")):
        parts.append(lines[index + 1].strip())
    return " ".join(parts)


def grep(text, term, rows=6):
    """(hits, section of the first hit, [(line number, anchor, section, line text) of the first `rows` hits])."""
    hits, section, anchor, first, shown = 0, None, None, None, []
    needle = term.lower()
    lines = text.splitlines()
    for number, line in enumerate(lines, 1):
        match = HEADING.match(line)
        if match:
            section = "§" + match.group(1)
        anchors = ANCHOR.findall(line)
        if anchors:
            anchor = anchors[-1]
        if needle in line.lower():
            hits += 1
            first = first or section or "top"
            if len(shown) < rows:
                shown.append((number, anchor, section, with_context(lines, number - 1)))
    return hits, first or "none", shown


def format_row(number, anchor, section, text):
    where = "#" + anchor if anchor else "top"
    if section:
        where += " (" + section + ")"
    if len(text) > MAX_ROW_CHARS:
        text = text[:MAX_ROW_CHARS - 1] + "…"
    return "  Z%d %s: %s" % (number, where, text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("sdk")
    parser.add_argument("terms", nargs="+")
    parser.add_argument("--date", default=datetime.date.today().isoformat())
    parser.add_argument("--rows", type=int, default=6, help="matched README lines printed per term (default 6)")
    args = parser.parse_args(argv)
    if (getattr(sys.stdout, "encoding", None) or "").lower().replace("-", "") != "utf8" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # the section sign must survive a Windows console
    readme = find_readme(Path(args.sdk))
    if readme is None:
        print("FEHLER: keine README.md in " + args.sdk)
        return 2
    raw = readme.read_bytes()
    if not raw.strip():
        print("FEHLER: README.md ist leer: " + str(readme))
        return 2
    if any(not term.strip() for term in args.terms):
        print("FEHLER: leerer Suchbegriff")
        return 2
    sdk_id = "sha256:" + hashlib.sha256(raw).hexdigest()[:12]
    text = raw.decode("utf-8", errors="replace")
    for term in args.terms:
        hits, section, shown = grep(text, term, max(args.rows, 0))
        print("SDK-GREP: sdk=%s readme=%s terms=%s hits=%d date=%s" % (sdk_id, section, term, hits, args.date))
        for row in shown:
            print(format_row(*row))
        if hits > len(shown):
            print("  (+%d weitere Zeilen, --rows %d zeigt mehr)" % (hits - len(shown), hits))
        if hits == 0:
            print("  Keine Zeile enthaelt den Begriff. Das belegt keine Luecke: die README ist englisch; Komponentenname (3.2), Ziel (3.1) und 'What the SDK does not do' mit englischen Begriffen suchen.")
        else:
            print("  Treffer sind Kontext, kein Beleg. Deckt eine Zeile die Funktion ab, ist es keine Luecke. Eine Luecke braucht zusaetzlich das woertliche README-Grenzzitat in der Checklistenzeile: README-Grenze: \"<Satz mit dem Begriff>\".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
