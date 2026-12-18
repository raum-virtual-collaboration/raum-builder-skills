"""python3 shadergraph_refs_check.py <shadergraph file or folder> [...] --target <project root> [--source <project root>] [--logs <dir>]

Shader Graph reference gate: a .shadergraph that is copied into another Unity project keeps GUID references to files that stay behind
(Custom Function nodes in file mode, Sub Graphs). This lists every such reference and resolves it against the *.meta files of the target project.

Reads per graph: "m_FunctionSource" of a Custom Function node (32-hex GUID; an empty value is string mode = inline code, skipped) and
"m_SerializedSubGraph" of a Sub Graph node (a JSON string that holds {"subGraph": {"fileID", "guid", "type"}}, so it is parsed twice).
--source: optional project root of the graphs; a reference is named by its path in the source when the source holds the GUID.
Output: one line per reference (RESOLVED / UNRESOLVED), then STATUS. Unresolved GUID = FAIL, named with its graph file.
NOTE: Unity does not document the .shadergraph JSON format; the keys above are read from files of Unity 2022/6 and may change with a Unity version.
Exit codes: see gate_common.py (0 PASS, 1 FAIL, 2 unusable or empty input).
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

NAME = "shadergraph_refs_check"
FUNCTION_SOURCE = re.compile(r'"m_FunctionSource"\s*:\s*"([^"]*)"')
SUB_GRAPH = re.compile(r'"m_SerializedSubGraph"\s*:\s*("(?:[^"\\]|\\.)*")')
GUID_LINE = re.compile(r"^guid:\s*([0-9a-fA-F]{32})\s*$", re.M)
HEX32 = re.compile(r"^[0-9a-fA-F]{32}$")


def references(text):
    """[(kind, guid)] of one .shadergraph text; raises ValueError for a Sub Graph value that is not the expected JSON."""
    found = []
    for value in FUNCTION_SOURCE.findall(text):
        if value == "":
            continue  # string mode: the function body is inline
        if not HEX32.match(value):
            raise ValueError("m_FunctionSource ist keine GUID: %s" % value[:40])
        found.append(("custom-function", value.lower()))
    for literal in SUB_GRAPH.findall(text):
        try:
            inner = json.loads(json.loads(literal))
            guid = inner["subGraph"]["guid"]
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError("m_SerializedSubGraph nicht lesbar (%s)" % exc.__class__.__name__)
        if not isinstance(guid, str) or not HEX32.match(guid):
            raise ValueError("Sub Graph ohne gueltige GUID")
        found.append(("sub-graph", guid.lower()))
    return found


def guid_index(root):
    """{guid: relative path of the asset} from every *.meta file under root (the asset is the meta file without '.meta')."""
    index = {}
    for meta in root.rglob("*.meta"):
        if not meta.is_file():
            continue
        match = GUID_LINE.search(meta.read_text(encoding="utf-8-sig", errors="replace"))
        if match:
            index.setdefault(match.group(1).lower(), meta.relative_to(root).as_posix()[:-5])
    return index


def collect(inputs):
    files, missing = [], []
    for item in inputs:
        path = Path(item)
        if path.is_dir():
            files.extend(sorted(path.rglob("*.shadergraph")))
        elif path.is_file():
            files.append(path)
        else:
            missing.append(str(path))
    return files, missing


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("graphs", nargs="+", help=".shadergraph files or folders")
    parser.add_argument("--target", required=True, help="Unity project root (or Assets folder) that must hold every referenced GUID")
    parser.add_argument("--source", help="project root of the graphs, to name the referenced assets by their source path")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    target = Path(args.target)
    if not target.is_dir():
        return unusable(NAME, "Zielprojekt fehlt: %s" % target, args.logs)
    if args.source and not Path(args.source).is_dir():
        return unusable(NAME, "Quellprojekt fehlt: %s" % args.source, args.logs)
    files, missing = collect(args.graphs)
    if missing:
        return unusable(NAME, "Eingabe fehlt: %s" % ", ".join(missing), args.logs)
    if not files:
        return unusable(NAME, ".shadergraph-Datei fehlt in der Eingabe", args.logs)
    target_index = guid_index(target)
    source_index = guid_index(Path(args.source)) if args.source else {}
    lines, errors = [], []
    for file in files:
        try:
            refs = references(file.read_text(encoding="utf-8-sig"))
        except ValueError as exc:
            return unusable(NAME, "%s: %s" % (file.name, exc), args.logs)
        for kind, guid in refs:
            origin = source_index.get(guid)
            label = "%s %s %s%s" % (file.name, kind, guid, " (Quelle: %s)" % origin if origin else "")
            if guid in target_index:
                lines.append("RESOLVED %s -> %s" % (label, target_index[guid]))
            else:
                lines.append("UNRESOLVED %s" % label)
                errors.append("%s: %s %s nicht im Zielprojekt (keine .meta mit dieser GUID)" % (file.name, kind, guid))
    return finish(NAME, errors, (), args.logs, lines)


if __name__ == "__main__":
    sys.exit(main())
