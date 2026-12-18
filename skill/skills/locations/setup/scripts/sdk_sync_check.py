"""Compare the SDK folder of a project with the reference SDK (sdk-source-update.sdk.md "SDK-Beschaffung und -Update").

  python3 sdk_sync_check.py <project>/Assets/_RAUM/SDK <reference>/Assets/_RAUM/SDK [--logs <dir>]

Byte-wise like `diff -rq` (SHA-256 per file; .git and .DS_Store ignored). Compare the SDK folders, not the repository
root (the reference repository also holds Packages/ and ProjectSettings/); a project or repository root that holds
Assets/_RAUM/SDK (or unity/Assets/_RAUM/SDK) is narrowed to that folder and the report says so. Unity's Temp/, Library/,
Logs/ and obj/ are never compared, and a file the open editor keeps locked is reported as unreadable (REVIEW) instead of
aborting the check (Windows, editor open, 2026-10-06). The reference path is always an argument:
where it comes from is written in exactly one place (sdk-source-and-level.sdk.md, "SDK-Referenzquelle"; field "SDK-Quelle" in
RAUM_MODE.md). Exit 1 on any difference: update the project SDK first, then re-verify every "SDK gap" row. An empty
folder is unusable.
"""
import argparse
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, unusable  # noqa: E402

IGNORED = {".git", ".DS_Store", "Temp", "Library", "Logs", "obj"}
UNREADABLE = "unreadable"
SDK_SUBPATHS = ("Assets/_RAUM/SDK", "unity/Assets/_RAUM/SDK")


def sdk_folder(path):
    """The SDK folder below a project / repository root, else the path itself (already an SDK folder)."""
    for sub in SDK_SUBPATHS:
        if (path / sub).is_dir():
            return path / sub
    return path


def tree(root):
    files = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if IGNORED & set(rel.parts) or not path.is_file():
            continue
        try:
            files[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:   # locked by the open editor (Windows) or no permission
            files[rel.as_posix()] = UNREADABLE
    return files


def compare(project, reference):
    mine, theirs = tree(project), tree(reference)
    only_project = sorted(set(mine) - set(theirs))
    only_reference = sorted(set(theirs) - set(mine))
    changed = sorted(p for p in set(mine) & set(theirs) if mine[p] != theirs[p])
    return only_project, only_reference, changed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project")
    parser.add_argument("reference")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    lines = []
    folders = []
    for given in (Path(args.project), Path(args.reference)):
        folder = sdk_folder(given)
        if folder != given:
            lines.append("verglichen: %s (SDK-Ordner unter %s)" % (folder, given))
        folders.append(folder)
    project, reference = folders
    if not reference.is_dir() or not tree(reference):
        return unusable("sdk_sync_check", "Referenz-SDK fehlt oder ist leer: %s (SDK-Quelle in RAUM_MODE.md pruefen)" % reference, args.logs)
    if not project.is_dir() or not tree(project):
        # Not a finding about the content: the project has no SDK copy yet (no Unity project, or the SDK not imported).
        # REVIEW (exit 3), not FAIL: "not applicable yet", to be repeated once the project exists.
        return finish("sdk_sync_check", [], ["noch kein Projekt-SDK unter %s: nach dem Anlegen des Projekts mit der SDK-Kopie wiederholen (kein Befund zum Inhalt)" % project], logs=args.logs, lines=["SDK differences: nicht geprueft"])
    mine, theirs = tree(project), tree(reference)
    unreadable = sorted({p for p, h in list(mine.items()) + list(theirs.items()) if h == UNREADABLE})
    only_project, only_reference, changed = compare(project, reference)
    changed = [c for c in changed if c not in unreadable]
    for label, items in (("nur im Projekt", only_project), ("nur in der Referenz", only_reference), ("geaendert", changed)):
        lines += ["%s: %s" % (label, item) for item in items[:20]]
    total = len(only_project) + len(only_reference) + len(changed)
    lines.append("SDK differences: %d" % total)
    lines += ["nicht lesbar: %s" % item for item in unreadable[:20]]
    reviews = ["%d Datei(en) nicht lesbar (vom Editor gesperrt?): nach dem Schliessen erneut pruefen" % len(unreadable)] if unreadable else []
    return finish("sdk_sync_check", ["%d Abweichung(en): Projekt-SDK angleichen" % total] if total else [], reviews, logs=args.logs, lines=lines)


if __name__ == "__main__":
    sys.exit(main())
