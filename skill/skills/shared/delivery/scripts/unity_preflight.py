"""python3 unity_preflight.py [--editor-log P] [--logs <dir>]

Unity editor preflight: fail in seconds with a plain reason instead of waiting 30 minutes. macOS and Windows.

  python3 unity_preflight.py [--editor-log <Editor.log>] [--logs <dir>]     (Windows: py -3 unity_preflight.py ...)

Editor.log default: macOS ~/Library/Logs/Unity/Editor.log, Windows %LOCALAPPDATA%/Unity/Editor/Editor.log.
macOS: the script never steals focus itself: the caller runs the `osascript ... activate` line right before it.
Windows: process check via tasklist, no foreground check (with several editors open the log is the first one's).
Checks: a Unity process runs, Unity is the frontmost app, no license error and no "error CS" in the Editor.log
tail (last 400 lines; a compile error that was fixed later can still stand in the tail: look at the line numbers).
The bridge answer is NOT checked here: before every editor request or build the agent calls the MCP tool
unity_editor_ping (or unity_editor_state) itself and notes the answer in the checklist; no answer within a few
seconds means "editor busy or hung", no further requests. Exit codes: see gate_common.py (1 on any problem).
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(next(p for p in Path(__file__).resolve().parents if (p / "shared/core/scripts/gate_common.py").is_file()) / "shared/core/scripts"))
from gate_common import finish  # noqa: E402

ACTIVATE = "osascript -e 'tell application \"Unity\" to activate'"
DEFAULT_LOG = "~/Library/Logs/Unity/Editor.log"
DEFAULT_LOG_WINDOWS = "%LOCALAPPDATA%/Unity/Editor/Editor.log"


def unity_running(pgrep_output):
    return bool(pgrep_output.strip())


def unity_running_windows(tasklist_output):
    return "unity.exe" in tasklist_output.lower()


def license_error(log_text):
    return "No valid Unity Editor license" in log_text


def compile_errors(log_text):
    return [line.strip() for line in log_text.splitlines() if "error CS" in line][-5:]


def frontmost_is_unity(frontmost_name):
    return frontmost_name.strip().lower().startswith("unity")


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def main(argv=None, runner=run, system=None):
    windows = (system or sys.platform).startswith("win")
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--editor-log", default=DEFAULT_LOG_WINDOWS if windows else DEFAULT_LOG)
    parser.add_argument("--logs")
    args = parser.parse_args(argv)
    problems = []
    if windows:
        if not unity_running_windows(runner("tasklist", "/FI", "IMAGENAME eq Unity.exe", "/NH")):
            problems.append("Unity-Prozess laeuft nicht (Absturz oder nicht gestartet)")
    else:
        if not unity_running(runner("pgrep", "-x", "Unity")):
            problems.append("Unity-Prozess laeuft nicht (Absturz oder nicht gestartet)")
        front = runner("osascript", "-e", 'tell application "System Events" to get name of first process whose frontmost is true')
        if front.strip() and not frontmost_is_unity(front):
            problems.append("Unity ist nicht im Vordergrund (frontmost: %s); davor ausfuehren: %s" % (front.strip(), ACTIVATE))
    log = Path(os.path.expandvars(args.editor_log)).expanduser()
    if log.is_file():
        tail = "".join(log.read_text(encoding="utf-8", errors="replace").splitlines(True)[-400:])
        if license_error(tail):
            problems.append("Lizenzfehler im Editor.log (No valid Unity Editor license)")
        problems += ["Compilerfehler: " + line for line in compile_errors(tail)]
    else:
        problems.append("Editor.log nicht gefunden: " + str(log))
    lines = [] if problems else ["PREFLIGHT OK"]
    return finish("unity_preflight", problems, logs=args.logs, lines=lines)


if __name__ == "__main__":
    sys.exit(main())
