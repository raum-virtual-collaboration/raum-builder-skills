"""python3 sdk_update.py --mode RAUM_MODE.md [--source <SDK reference repo>|auto] [--project <project root>] [--no-pull] [--logs <dir>]

SDK update, exactly once at the start of a customer-way job (Master router, step "SDK-Update").

1. Source = --source, else the line "SDK-Quelle:" in RAUM_MODE.md (where it comes from and how to change it:
   sdk-source-and-level.sdk.md, section "SDK-Referenzquelle"). No source = unusable input. "auto" = the SDK project this skill
   is cloned into (the nearest folder above this script with Assets/_RAUM/SDK/README.md); if none is found (the normal case when
   unpacked outside Unity Assets/), falls back cleanly to "plugin" with an informational note; if neither exists = unusable.
   "plugin" = the README the plugin ships (skill/sdk/README.md, the stamped README of the last deploy): the source for
   a customer without a clone. A source may also be any folder holding README.md directly (an SDK folder, a download).
2. `git -C <source> pull --ff-only` (skipped with --no-pull, then the report says the source was not updated; also
   skipped when the source has uncommitted changes to tracked files, e.g. it is the project being worked in). A source
   without git (download) and the plugin source (also inside the git clone of the plugin) are not pulled: its stand is the README's stamp line (commit and date).
3. Writes into RAUM_MODE.md: "SDK-Stand: <commit> <date>" (git HEAD of the source), "SDK-Level: <n>" and
   "SDK-Stempel: API level <n>, built <date> from RAUM source <commit>" (the stamp line under the title of the
   source README, the only place that names the API level; no skill text states a level, every sentence that needs
   one reads these keys), and "SDK-Quelle:" from --source only when the file has none yet (an existing entry is
   kept: the project may be shared between machines with different clone paths).
4. Drift check: the stamp of the README in the project copy (<project root>/Assets/_RAUM/SDK/README.md, project
   root = the folder of RAUM_MODE.md unless --project is given) against the stamp of the source README. Different
   stamps are a REVIEW (exit 3): align the project copy (sdk_sync_check.py) and re-prove every SDK-gap row; never
   silently work against an outdated copy. Project = source, or no SDK in the project yet: no comparison, said in
   the report. A source README without a stamp line is a REVIEW too. Exit codes: see gate_common.py.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish, parse_mode, set_mode_value, unusable  # noqa: E402

README_PATH = Path("Assets") / "_RAUM" / "SDK" / "README.md"
# The README the plugin ships (skill/sdk/README.md, the stamped README of the last deploy, refreshed by
# build/scripts/sync_sdk_readme.py or by the SDK deploy): the source for a customer without a clone of the SDK project.
PLUGIN_SDK = Path(__file__).resolve().parents[4] / "sdk"


def plugin_sdk():
    """The plugin's sdk/ folder; RAUM_SKILL_SDK overrides it (tests, a copy kept elsewhere)."""
    return Path(os.environ.get("RAUM_SKILL_SDK") or PLUGIN_SDK)
STAMP = re.compile(r"SDK stand:\s*API level\s*(\d+)\s*,\s*built\s*(\d{4}-\d{2}-\d{2})\s*from RAUM source\s*([0-9a-f]{7,40})", re.I)
STAMP_SCAN_LINES = 40  # the stamp sits right under the title


def git(repo, *args):
    result = subprocess.run(["git", "-C", str(repo)] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    if result.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), (result.stderr or result.stdout).strip()))
    return result.stdout.strip()


def parse_stamp(readme_text):
    """(level, date, commit) of the stamp line under the README title, or None (no stamp, e.g. an unstamped development copy)."""
    for line in readme_text.splitlines()[:STAMP_SCAN_LINES]:
        match = STAMP.search(line)
        if match:
            return int(match.group(1)), match.group(2), match.group(3).lower()
    return None


def stamp_text(stamp):
    return "API level %d, built %s from RAUM source %s" % stamp


def same_commit(a, b):
    return a.startswith(b) or b.startswith(a)


def same_stamp(a, b):
    """Same SDK stand: same level and same RAUM source commit (the build date follows from the commit)."""
    return a[0] == b[0] and same_commit(a[2], b[2])


def find_readme(root):
    """The SDK README below a project root (Assets/_RAUM/SDK/README.md) or directly in an SDK folder (README.md: the
    folder Assets/_RAUM/SDK itself, the plugin's sdk/ folder, a downloaded copy)."""
    for candidate in (Path(root) / README_PATH, Path(root) / "README.md"):
        if candidate.is_file():
            return candidate
    return None


def is_git_repo(path):
    try:
        result = subprocess.run(["git", "-C", str(path), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return result.returncode == 0 and result.stdout.strip() == "true"


def enclosing_sdk_project():
    for folder in Path(__file__).resolve().parents:
        if (folder / README_PATH).is_file():
            return folder
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--mode", required=True)
    parser.add_argument("--source")
    parser.add_argument("--project", help="project root holding the SDK copy (default: the folder of --mode)")
    parser.add_argument("--no-pull", action="store_true")
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    mode_path = Path(args.mode)
    mode = parse_mode(mode_path.read_text(encoding="utf-8-sig")) if mode_path.is_file() else {}
    source = args.source or mode.get("SDK-Quelle")
    if not source:
        return unusable("sdk_update", "keine SDK-Quelle: --source angeben oder 'SDK-Quelle:' in RAUM_MODE.md eintragen (sdk-source-and-level.sdk.md#sdk-referenzquelle)", args.logs)
    reviews, lines = [], []
    if source == "auto":
        found = enclosing_sdk_project()
        if found is None:
            fallback = plugin_sdk()
            if find_readme(fallback) is not None:
                lines.append("--source auto: kein SDK-Projekt (Assets/_RAUM/SDK/README.md) oberhalb des Skills gefunden; verwende mitgelieferte Plugin-README (%s)" % fallback)
                source = "plugin"
            else:
                return unusable("sdk_update", "--source auto: kein SDK-Projekt (Assets/_RAUM/SDK/README.md) oberhalb des Skills und keine Plugin-README (%s); Quelle angeben (sdk-source-and-level.sdk.md#sdk-referenzquelle)" % (fallback / "README.md"), args.logs)
        else:
            source = args.source = str(found)
    from_plugin = source == "plugin"
    if from_plugin:
        folder = plugin_sdk()
        if find_readme(folder) is None:
            return unusable("sdk_update", "--source plugin: das Plugin bringt keine SDK-README mit (%s): build/scripts/sync_sdk_readme.py ausfuehren oder eine Quelle angeben" % (folder / "README.md"), args.logs)
        source = args.source = str(folder)
    source = Path(source).expanduser()
    source_readme = find_readme(source)
    if source_readme is None:
        return unusable("sdk_update", "die Quelle enthaelt keine %s und keine README.md: %s" % (README_PATH.as_posix(), source), args.logs)
    source_stamp = parse_stamp(source_readme.read_text(encoding="utf-8-sig", errors="replace"))
    # The plugin's own folder is never a SDK repo, even inside the git clone the plugin was installed from: never pulled, the stand is the stamp.
    if not from_plugin and is_git_repo(source):
        try:
            if args.no_pull:
                reviews.append("Quelle nicht aktualisiert (--no-pull): Stand kann veraltet sein")
            elif git(source, "status", "--porcelain", "--untracked-files=no"):
                reviews.append("Quelle nicht aktualisiert: lokale Aenderungen in der Quelle (nicht gezogen, Stand kann veraltet sein)")
            else:
                git(source, "pull", "--ff-only")
            head = git(source, "rev-parse", "--short", "HEAD")
            date = git(source, "show", "-s", "--format=%cs", "HEAD")
            subject = git(source, "show", "-s", "--format=%s", "HEAD")
        except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
            return unusable("sdk_update", str(exc), args.logs)
    else:
        # A folder without git (the plugin's README, also inside a git clone of the plugin; a downloaded copy): the stand is the README's stamp line.
        if source_stamp is None:
            return unusable("sdk_update", "Quelle ohne Git und ohne Stempelzeile in der README: kein Stand feststellbar (%s)" % source, args.logs)
        head, date, subject = source_stamp[2][:9], source_stamp[1], "Stand aus der Stempelzeile der README (Quelle ohne Git)"
        lines.append("Quelle ohne Git: Stand aus der Stempelzeile der README, nicht gezogen")
    set_mode_value(mode_path, "SDK-Stand", "%s %s" % (head, date))
    if source_stamp is not None:
        set_mode_value(mode_path, "SDK-Level", str(source_stamp[0]))
        set_mode_value(mode_path, "SDK-Stempel", stamp_text(source_stamp))
    kept = mode.get("SDK-Quelle")
    if args.source and not kept:
        set_mode_value(mode_path, "SDK-Quelle", args.source)
    short_subject = subject if len(subject) <= 80 else subject[:80].rsplit(" ", 1)[0] + " ..."
    lines += ["SDK-Quelle: %s" % source, "SDK-Stand: %s %s (%s)" % (head, date, short_subject)]
    if source_stamp is None:
        reviews.append("die README der Quelle traegt keine Stempelzeile ('SDK stand: API level ...' unter dem Titel): SDK-Level und SDK-Stempel nicht eingetragen, Stand nur als Git-Commit belegt")
    else:
        lines.append("SDK-Stempel: " + stamp_text(source_stamp))
    if args.source and kept and kept != args.source:
        # A project shared between machines (for example a macOS clone path, run on Windows) keeps its entry
        lines.append("SDK-Quelle in RAUM_MODE.md bleibt %s: --source galt nur fuer diesen Lauf" % kept)
    project = Path(args.project) if args.project else mode_path.resolve().parent
    project_readme = find_readme(project)
    if project_readme is None:
        lines.append("Projekt-SDK nicht gefunden (%s unter %s): kein Stempel-Abgleich" % (README_PATH.as_posix(), project))
    elif project_readme.resolve() == source_readme.resolve():
        lines.append("Arbeitsprojekt ist die Quelle: kein Stempel-Abgleich")
    elif source_stamp is not None:
        project_stamp = parse_stamp(project_readme.read_text(encoding="utf-8", errors="replace"))
        if project_stamp is None:
            reviews.append("DRIFT: die README des Projekt-SDK traegt keine Stempelzeile, die Quelle steht auf '%s': Projekt-SDK angleichen (sdk_sync_check.py), danach jede SDK-Luecken-Zeile neu belegen" % stamp_text(source_stamp))
        elif not same_stamp(project_stamp, source_stamp):
            reviews.append("DRIFT: Projekt-SDK '%s', Quelle '%s': Projekt-SDK angleichen (sdk_sync_check.py), danach jede SDK-Luecken-Zeile neu belegen" % (stamp_text(project_stamp), stamp_text(source_stamp)))
        else:
            lines.append("Projekt-SDK und Quelle tragen denselben Stempel")
    return finish("sdk_update", [], reviews, args.logs, lines)


if __name__ == "__main__":
    sys.exit(main())
