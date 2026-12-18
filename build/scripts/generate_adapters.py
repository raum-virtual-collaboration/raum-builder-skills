"""Generate vendor adapters in the Agent Skills format (SKILL.md with name/description
frontmatter) from skill.json + content.md. Read-only against skills/, writes only under
adapters/. Python 3.9+, standard library only.

  adapters/claude-code/skills/<name>/SKILL.md          (Claude Code plugin skills)
  adapters/codex/<name>/SKILL.md + agents/openai.yaml  (Codex; interface + policy only)

Only manifests with "exposed": true (the segment routers) get adapters; modules
("exposed": false or missing) are reached through the routers. Adapters of skills that are
no longer exposed, and the retired adapters/openai/ folder, are deleted.

Path handling (sources keep real relative Markdown links so build/validate.py can check them):
- Markdown links outside code fences are recomputed relative to the adapter's SKILL.md.
- The placeholder {{SKILL_ROOT}} (= the skill/ folder) is replaced by ${CLAUDE_PLUGIN_ROOT}
  in the Claude Code adapter and by ${RAUM_SKILL_ROOT} in the Codex adapter. Codex has no plugin
  root variable and runs commands in the customer's project folder, so a path relative to the
  SKILL.md would point into the wrong folder; the Codex preamble therefore tells the agent to set
  RAUM_SKILL_ROOT to the absolute skill/ folder, derived from the absolute path of the SKILL.md
  (skill/ = three folders up from it). Use the placeholder only in commands.

Run: python3 build/scripts/generate_adapters.py (from package root)
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote, unquote

BASE = Path(__file__).resolve().parent.parent.parent
SKILL_ROOT = BASE / "skill"
SKILLS_DIR = SKILL_ROOT / "skills"
ADAPTERS_DIR = SKILL_ROOT / "adapters"

PLACEHOLDER = "{{SKILL_ROOT}}"
CLAUDE_ROOT = "${CLAUDE_PLUGIN_ROOT}"
CODEX_ROOT = "${RAUM_SKILL_ROOT}"
# Agent Skills standard (Claude Code and Codex read the same format)
NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
RESERVED_WORDS = ("anthropic", "claude")
MAX_DESCRIPTION = 1024
LINK = re.compile(r"(\[[^\]\n]*\]\()([^)\s#]+)((?:#[^)\s]*)?\))")
FENCE = re.compile(r"^[ ]{0,3}(`{3,}|~{3,})[^\n]*\n.*?^[ ]{0,3}\1[`~]*[ \t]*$", re.M | re.S)
INLINE_CODE = re.compile(r"(`+)(?!`).+?(?<!`)\1(?!`)", re.S)
YAML_WORDS = {"true", "false", "null", "yes", "no", "on", "off", "~"}


def yaml_scalar(value: str) -> str:
    """Quote a scalar as JSON (a valid YAML flow scalar) whenever it contains
    characters that would otherwise change YAML's parse (colon, quote,
    hash, newline) or leading/trailing whitespace."""
    if (any(c in value for c in ':\n"\'#') or value != value.strip() or not value
            or value[0] in "[{*&!|>%@`," or value in ("-", "?") or value.startswith(("- ", "? "))
            or value.lower() in YAML_WORDS or _is_number(value)):
        return json.dumps(value, ensure_ascii=False)
    return value


def _is_number(value: str) -> bool:
    try:
        float(value.replace("_", "x"))
        return True
    except ValueError:
        return False


def is_exposed(manifest) -> bool:
    """Fail closed: a manifest without an explicit "exposed": true is a module."""
    return manifest.get("exposed", False) is True


def name_errors(manifest):
    """Agent Skills rules for an exposed skill: name and description."""
    errors = []
    name, description = manifest.get("name", ""), manifest.get("description", "")
    if not NAME_RE.match(name):
        errors.append("name %r must match [a-z0-9-] and be at most 64 characters" % name)
    if any(word in name for word in RESERVED_WORDS):
        errors.append("name %r contains a reserved word" % name)
    if not description.strip() or len(description) > MAX_DESCRIPTION:
        errors.append("description of %s must have 1..%d characters (has %d)" % (name, MAX_DESCRIPTION, len(description)))
    if re.search(r"<[^>]*>", name + description):
        errors.append("name/description of %s must not contain XML tags" % name)
    return errors


def load_skill(skill_json_path: Path):
    """Load manifest and entry text; raise ValueError with the manifest path on any problem."""
    try:
        manifest = json.loads(skill_json_path.read_text(encoding="utf-8"))
        if not isinstance(manifest, dict):
            raise ValueError("manifest must be a JSON object")
        entry = manifest.get("entry", "content.md")
        if not isinstance(entry, str):
            raise ValueError('"entry" must be a string')
        content_path = skill_json_path.parent / entry
        return manifest, content_path.read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        raise ValueError("%s: %s" % (skill_json_path, exc)) from exc


def rewrite_links(text: str, source_dir: Path, adapter_dir: Path) -> str:
    """Recompute relative Markdown links (outside code fences) for the adapter folder."""
    def fix(match):
        target = match.group(2)
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.\-]*:", target):
            return match.group(0)
        decoded = unquote(target)
        resolved = (source_dir / decoded).resolve()
        if not resolved.exists():
            raise ValueError("broken link %s in %s" % (target, source_dir))
        relative = Path(os.path.relpath(resolved, adapter_dir.resolve())).as_posix()
        if decoded != target:
            relative = quote(relative, safe="/")
        return match.group(1) + relative + match.group(3)

    def fix_prose(chunk):
        out, pos = [], 0
        for span in INLINE_CODE.finditer(chunk):
            out.append(LINK.sub(fix, chunk[pos:span.start()]))
            out.append(span.group(0))
            pos = span.end()
        out.append(LINK.sub(fix, chunk[pos:]))
        return "".join(out)

    parts, last = [], 0
    for fence in FENCE.finditer(text):
        parts.append(fix_prose(text[last:fence.start()]))
        parts.append(fence.group(0))
        last = fence.end()
    parts.append(fix_prose(text[last:]))
    return "".join(parts)


def render_body(content: str, source_dir: Path, adapter_dir: Path, root_ref: str) -> str:
    return rewrite_links(content, source_dir, adapter_dir).replace(PLACEHOLDER, root_ref)


def frontmatter(manifest) -> str:
    return (
        "---\n"
        f"name: {yaml_scalar(manifest['name'])}\n"
        f"description: {yaml_scalar(manifest['description'])}\n"
        "---\n\n"
    )


def render_claude_skill(manifest, content, source_dir: Path, out_dir: Path) -> dict:
    """Render the Claude Code adapter in memory: {relative file path: text}."""
    body = render_body(content, source_dir, out_dir, CLAUDE_ROOT)
    return {"SKILL.md": frontmatter(manifest) + body}


def render_codex_skill(manifest, content, source_dir: Path, out_dir: Path) -> dict:
    """Render the Codex adapter in memory: {relative file path: text}."""
    root_rel = Path(os.path.relpath(SKILL_ROOT.resolve(), out_dir.resolve())).as_posix()
    preamble = (
        f"> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `{root_rel}` von hier. "
        f"Befehle benutzen `{CODEX_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. "
        f"Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:\n"
        f">\n"
        f"> `export RAUM_SKILL_ROOT=\"$(cd \"<absoluter Ordner dieser SKILL.md>/{root_rel}\" && pwd)\"`\n\n"
    )
    body = render_body(content, source_dir, out_dir, CODEX_ROOT)
    display = manifest.get("display_name", manifest["name"])
    short = manifest.get("short_description", manifest["description"][:120])
    implicit = "true" if manifest.get("allow_implicit_invocation", True) else "false"
    return {
        "SKILL.md": frontmatter(manifest) + preamble + body,
        "agents/openai.yaml": (
            "interface:\n"
            f"  display_name: {yaml_scalar(display)}\n"
            f"  short_description: {yaml_scalar(short)}\n"
            "policy:\n"
            f"  allow_implicit_invocation: {implicit}\n"
        ),
    }


def write_files(out_dir: Path, files: dict) -> None:
    for relative, text in files.items():
        target = out_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as handle:  # LF on every OS (Path.write_text(newline=) needs 3.10): the manifest hashes the bytes
            handle.write(text)


def is_adapter_dir(path: Path, markers) -> bool:
    return path.is_dir() and any((path / marker).is_file() for marker in markers)


def prune_stale(names) -> None:
    """Delete adapters whose skill is not exposed (any more) and the retired openai folder."""
    for parent, markers in ((ADAPTERS_DIR / "claude-code" / "skills", ("SKILL.md",)),
                            (ADAPTERS_DIR / "codex", ("SKILL.md", "agents/openai.yaml"))):
        if parent.is_dir():
            for child in sorted(parent.iterdir()):
                if is_adapter_dir(child, markers) and child.name not in names:
                    shutil.rmtree(child)
                    print(f"removed stale adapter {child.relative_to(ADAPTERS_DIR)}")
    retired = ADAPTERS_DIR / "openai"
    if retired.is_dir():
        shutil.rmtree(retired)
        print("removed retired adapters/openai (replaced by adapters/codex)")


def main() -> int:
    skill_manifests = sorted(SKILLS_DIR.rglob("skill.json"))
    if not skill_manifests:
        print("No skill.json files found under " + str(SKILLS_DIR), file=sys.stderr)
        return 1
    try:
        loaded = [(p, *load_skill(p)) for p in skill_manifests]
    except ValueError as exc:
        print("Invalid skill manifest: " + str(exc), file=sys.stderr)
        return 1
    exposed = [(p, m, c) for p, m, c in loaded if is_exposed(m)]
    if not exposed:
        print('No skill.json with "exposed": true under ' + str(SKILLS_DIR), file=sys.stderr)
        return 1
    missing = ["%s: exposed skill needs a string \"name\" and \"description\"" % p for p, m, _ in exposed
               if not isinstance(m.get("name"), str) or not isinstance(m.get("description"), str)]
    if missing:
        print("Invalid skill manifest: " + "\n".join(missing), file=sys.stderr)
        return 1
    names = [m["name"] for _, m, _ in exposed]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    if duplicates:
        print("Duplicate exposed skill names: " + ", ".join(duplicates), file=sys.stderr)
        return 1
    problems = [e for _, m, _ in exposed for e in name_errors(m)]
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    # Atomic: render everything in memory first, write only if every skill rendered.
    planned = []
    try:
        for skill_json_path, manifest, content in exposed:
            source_dir = skill_json_path.parent
            claude_dir = ADAPTERS_DIR / "claude-code" / "skills" / manifest["name"]
            codex_dir = ADAPTERS_DIR / "codex" / manifest["name"]
            planned.append((claude_dir, render_claude_skill(manifest, content, source_dir, claude_dir)))
            planned.append((codex_dir, render_codex_skill(manifest, content, source_dir, codex_dir)))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    for out_dir, files in planned:
        write_files(out_dir, files)
    for skill_json_path, manifest, _ in exposed:
        print(f"generated adapters for {manifest['name']} ({skill_json_path.parent.relative_to(SKILLS_DIR)})")
    prune_stale(set(names))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
