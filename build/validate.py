"""Read-only, standard-library validation of the unpacked RAUM knowledge base.

Run: python3 build/validate.py (from the package root)
This validates the knowledge package, never executes archived authoring scripts,
never starts Unity, and does not access the original RAUM workspace.
"""
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from package_scope import in_package  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent / 'scripts'))
import generate_adapters  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
LINK = re.compile(r'!?\[[^\]\n]*\]\((<[^>\n]+>|[^)\n]+)\)')
REF = re.compile(r'^\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)', re.M)

def text_without_fences(text):
    return re.sub(r'^```[^\n]*\n.*?^```\s*$', '', text, flags=re.M | re.S)

_ANCHOR_CACHE = {}


def anchors(text):
    result = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)["\']', text))
    counts = {}
    for match in re.finditer(r'^#{1,6}\s+(.+?)\s*#*$', text_without_fences(text), re.M):
        title = re.sub(r'<[^>]+>', '', match[1])
        title = re.sub(r'\[([^]]+)\]\([^)]*\)', r'\1', title)
        slug = re.sub(r'[^\w\-\s]', '', title.lower()).replace(' ', '-')
        counter = counts.get(slug, 0)
        counts[slug] = counter + 1
        result.add(slug if counter == 0 else slug + '-' + str(counter))
    return result


def anchors_for_file(path):
    resolved = path.resolve()
    stat = resolved.stat()
    key = (str(resolved), stat.st_mtime_ns, stat.st_size)
    cached = _ANCHOR_CACHE.get(key)
    if cached is None:
        cached = anchors(resolved.read_text(encoding='utf-8'))
        _ANCHOR_CACHE[key] = cached
    return cached

ROUTER_SECTIONS = ('Wann dieses Segment', 'Modus bestimmen', 'Pflicht-Lesen je Modus', 'Bei Bedarf', 'Abschluss-Gate')
GATE_FIRST = 'Bevor du fertig meldest'
MAX_ROUTER_LINES = 500
COMMAND_PATH = re.compile(r'\{\{SKILL_ROOT\}\}/([A-Za-z0-9_.\-/]+)')
WORKING_SEGMENTS = ('raum-model', 'raum-location-setup', 'raum-interaction', 'raum-verify', 'raum-build')
PFLICHTEN_SECTION = re.compile(r'^## Pflichten[ \t]*$(.*?)(?=^## |\Z)', re.M | re.S)


GATE_SCRIPT = re.compile(r'\b([a-z0-9_]+\.py)\b')
PROFILES = ('internal', 'public')
PROFILE_REL = 'build/profile.json'
ABNAHME_FILE = 'abnahme-vor-upload.sdk.md'


def read_profile(base):
    """(profile, error) from <base>/build/profile.json; without the file the profile is "internal" (the full skill).
    The release writes {"profile": "public"} into the public package."""
    path = Path(base) / PROFILE_REL
    if not path.is_file():
        return 'internal', None
    try:
        value = json.loads(path.read_text(encoding='utf-8')).get('profile')
    except (ValueError, AttributeError) as exc:
        return 'internal', PROFILE_REL + ' is not valid: ' + str(exc)
    return (value if isinstance(value, str) else str(value)), None


def check_public_acceptance(name, segment_dir, plain):
    """R5 of the profile "public": no obligations.json, and the router links the Abnahme file (which must exist)."""
    errors = []
    if (segment_dir / 'obligations.json').exists():
        errors.append('R5 ' + name + ' has an obligations.json (not allowed in profile public)')
    targets = [unquote(m[1].strip('<>').split('#', 1)[0]) for m in LINK.finditer(plain)]
    linked = [t for t in targets if t and t.replace('\\', '/').rsplit('/', 1)[-1] == ABNAHME_FILE]
    if not linked:
        errors.append('R5 ' + name + ' does not link ' + ABNAHME_FILE + ' (profile public)')
    elif not any((segment_dir / t).resolve().is_file() for t in linked):
        errors.append('R5 ' + name + ' links ' + ABNAHME_FILE + ' but the file is missing (profile public)')
    return errors


def obligation_answer_ok(value):
    """A "core" or "sdk" answer: a path#anchor string, or a code object {"code": "<CODE>"}."""
    if isinstance(value, dict):
        return isinstance(value.get('code'), str) and bool(value['code'].strip())
    return isinstance(value, str) and '#' in value.strip('#') and not value.startswith('#')


def check_obligations(name, segment_dir, plain, skill_root=None, known_scripts=None):
    """R5 for one working segment: section "Pflichten", obligations.json, every ID cited in the section,
    every row with a usable "core" and "sdk" answer whose target file, #anchor, and gate scripts exist."""
    errors = []
    match = PFLICHTEN_SECTION.search(plain)
    if not match:
        errors.append('R5 ' + name + ' lacks the section "## Pflichten"')
    manifest = segment_dir / 'obligations.json'
    if not manifest.is_file():
        errors.append('R5 ' + name + ' has no obligations.json')
        return errors
    try:
        rows = json.loads(manifest.read_text(encoding='utf-8'))
    except ValueError as exc:
        return errors + ['R5 ' + name + ' obligations.json is not valid JSON: ' + str(exc)]
    if not isinstance(rows, list) or not rows:
        return errors + ['R5 ' + name + ' obligations.json must be a non-empty list']
    section = match.group(1) if match else ''
    for position, row in enumerate(rows):
        oid = row.get('id') if isinstance(row, dict) else None
        if not isinstance(oid, str) or not oid:
            errors.append('R5 ' + name + ' obligations.json row ' + str(position + 1) + ' has no "id"')
            continue
        if match and not re.search(r'(?<![\w-])' + re.escape(oid) + r'(?![\w-])', section):
            errors.append('R5 ' + name + ' obligation ' + oid + ' is not cited in the section Pflichten')
        for key in ('core', 'sdk'):
            val = row.get(key)
            if not obligation_answer_ok(val):
                errors.append('R5 ' + name + ' obligation ' + oid + ' has no usable "' + key + '" (path#anchor or {"code": ...})')
            elif isinstance(val, str) and skill_root is not None:
                path_part, _, fragment = val.partition('#')
                dest = (skill_root / path_part).resolve()
                if not dest.is_file():
                    errors.append('R5 ' + name + ' obligation ' + oid + ' "' + key + '" missing target file: ' + path_part)
                elif fragment and dest.suffix == '.md' and fragment not in anchors_for_file(dest):
                    errors.append('R5 ' + name + ' obligation ' + oid + ' "' + key + '" missing anchor: ' + val)
        gate_cmd = row.get('gate')
        if isinstance(gate_cmd, str) and gate_cmd.strip() and known_scripts is not None:
            for script_name in sorted(set(GATE_SCRIPT.findall(gate_cmd))):
                if script_name not in known_scripts:
                    errors.append('R5 ' + name + ' obligation ' + oid + ' gate cites missing script: ' + script_name)
    return errors


def check_routing(skill_root, profile='internal'):
    """Ratchet for the segment routers (spec 2026-10-02 section 5). Returns error strings.

    R0 manifests: boolean "exposed", unique "name", "reads" names exist; every exposed skill has an
       Agent-Skills-conform name (= folder name), a description of at most 1024 characters with
       "Use when" and "Not for".
    R1 every module (exposed false) is reachable from at least one router (reads or a link).
    R2 every exposed skill lives under skills/segments/, has the Gate-First line before the first
       section, the five router sections in order and at most 500 lines.
    R3 adapters exist for exactly the exposed skills (claude-code and codex folders, no adapters/openai)
       and contain no unresolved {{SKILL_ROOT}} placeholder.
    R4 command paths ({{SKILL_ROOT}}/...) cited in a router exist.
    R5 every working segment (model, location-setup, interaction, verify, build) exists, has the section
       "## Pflichten" and an obligations.json; every ID is cited in that section; every row has "core" and
       "sdk" as path#anchor or {"code": ...}.
       Profile "public" (build/profile.json of the public package) replaces the obligations part: every working
       segment links abnahme-vor-upload.sdk.md (the file exists) and has no obligations.json.
    """
    errors = []
    if profile not in PROFILES:
        return ['R5 unknown profile: ' + str(profile)]
    skills_dir = skill_root / 'skills'
    manifests = {}
    for manifest_path in sorted(skills_dir.rglob('skill.json')):
        rel = manifest_path.parent.relative_to(skills_dir).as_posix()
        try:
            manifests[rel] = json.loads(manifest_path.read_text(encoding='utf-8'))
        except ValueError as exc:
            errors.append('R0 invalid skill.json: ' + rel + ': ' + str(exc))
    names = {}
    for rel, manifest in manifests.items():
        if not isinstance(manifest.get('exposed'), bool):
            errors.append('R0 skill.json without boolean "exposed": ' + rel)
        names.setdefault(manifest.get('name'), []).append(rel)
    for name, rels in names.items():
        if len(rels) > 1:
            errors.append('R0 duplicate skill name ' + str(name) + ': ' + ', '.join(rels))
    for rel, manifest in manifests.items():
        for target in manifest.get('reads', []):
            if target not in names:
                errors.append('R0 unknown reads entry in ' + rel + ': ' + target)
    exposed = {rel: m for rel, m in manifests.items() if m.get('exposed') is True}
    modules = {rel: m for rel, m in manifests.items() if m.get('exposed') is False}
    reached_names, reached_dirs = set(), set()
    known_scripts = {p.name for p in skill_root.rglob('*.py') if '__pycache__' not in p.parts}
    for rel, manifest in exposed.items():
        name = str(manifest.get('name'))
        errors.extend('R0 ' + problem for problem in generate_adapters.name_errors(manifest))
        description = manifest.get('description', '')
        for phrase in ('Use when', 'Not for'):
            if phrase not in description:
                errors.append('R0 description of ' + name + ' lacks "' + phrase + '"')
        if not rel.startswith('segments/'):
            errors.append('R2 exposed skill outside skills/segments/: ' + rel)
        elif rel != 'segments/' + name:
            errors.append('R0 name ' + name + ' differs from its folder: ' + rel)
        content_path = skills_dir / rel / manifest.get('entry', 'content.md')
        if not content_path.is_file():
            errors.append('R2 router content missing: ' + rel)
            continue
        text = content_path.read_text(encoding='utf-8')
        plain = text_without_fences(text)
        if GATE_FIRST not in plain.split('\n## ', 1)[0]:
            errors.append('R2 router ' + name + ' lacks the Gate-First line ("' + GATE_FIRST + '") before the first section')
        if len(text.splitlines()) > MAX_ROUTER_LINES:
            errors.append('R2 router ' + name + ' has more than ' + str(MAX_ROUTER_LINES) + ' lines')
        headings = [h.strip() for h in re.findall(r'^## (.+?)\s*$', plain, re.M)]
        position = 0
        for section in ROUTER_SECTIONS:
            if section in headings[position:]:
                position = headings.index(section, position) + 1
            else:
                errors.append('R2 router ' + name + ' lacks section "## ' + section + '" (or out of order)')
        if name in WORKING_SEGMENTS and profile == 'public':
            errors.extend(check_public_acceptance(name, content_path.parent, plain))
        elif name in WORKING_SEGMENTS:
            errors.extend(check_obligations(name, content_path.parent, plain, skill_root=skill_root, known_scripts=known_scripts))
        reached_names.update(manifest.get('reads', []))
        for raw in (m[1] for m in LINK.finditer(plain)):
            target = unquote(raw.strip('<>').split('#', 1)[0])
            if target and not re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*:', target):
                reached_dirs.add((content_path.parent / target).resolve())
        for cited in sorted(set(COMMAND_PATH.findall(text))):
            cited = cited.rstrip('.,;:)')
            if not (skill_root / cited).exists():
                errors.append('R4 router ' + name + ' cites missing command path: ' + cited)
    exposed_names = {str(m.get('name')) for m in exposed.values()}
    for name in WORKING_SEGMENTS:
        if name not in exposed_names:
            errors.append('R5 working segment ' + name + ' is missing')
    for rel, manifest in modules.items():
        module_dir = (skills_dir / rel).resolve()
        linked = any(module_dir == d or module_dir in d.parents for d in reached_dirs)
        if manifest.get('name') not in reached_names and not linked:
            errors.append('R1 module not reachable from any router: ' + rel)
    expected = {m.get('name') for m in exposed.values()}
    claude_dir = skill_root / 'adapters' / 'claude-code' / 'skills'
    codex_dir = skill_root / 'adapters' / 'codex'
    actual_claude = {p.name for p in claude_dir.iterdir() if p.is_dir()} if claude_dir.is_dir() else set()
    actual_codex = {p.name for p in codex_dir.iterdir() if p.is_dir()} if codex_dir.is_dir() else set()
    for label, actual in (('claude-code', actual_claude), ('codex', actual_codex)):
        for name in sorted(actual - expected):
            errors.append('R3 stale ' + label + ' adapter: ' + name)
        for name in sorted(expected - actual):
            errors.append('R3 missing ' + label + ' adapter: ' + name)
    if (skill_root / 'adapters' / 'openai').exists():
        errors.append('R3 retired adapters/openai still exists')
    for name in sorted(expected & actual_codex):
        if not (codex_dir / name / 'agents' / 'openai.yaml').is_file():
            errors.append('R3 codex adapter without agents/openai.yaml: ' + name)
    for path in sorted(skill_root.glob('adapters/**/SKILL.md')):
        adapter_text = path.read_text(encoding='utf-8')
        if '{{' in text_without_fences(adapter_text) or '{{SKILL_ROOT}}' in adapter_text:
            errors.append('R3 unresolved placeholder in ' + path.relative_to(skill_root).as_posix())
    return errors


def run():
    errors, checked_links, checked_hashes, json_count = [], 0, 0, 0
    files = [p for p in BASE.rglob('*') if p.is_file()
             and in_package(p.relative_to(BASE).as_posix())]
    for path in files:
        rel = path.relative_to(BASE).as_posix()
        if path.is_symlink():
            errors.append('Symlink is not portable: ' + rel)
        portable_kit = rel in {
            'skill/skills/locations/setup/reference/placement-gizmos/placement-gizmos-1-0.unitypackage',
            'skill/skills/locations/setup/reference/placement-gizmos/placement-gizmos-1-1.unitypackage',
        }
        repo_tooling = rel in {'.gitignore', 'LICENSE'} or re.fullmatch(r'build/docs/learnings/eingang/RAUM_LEARNINGS_[A-Za-z0-9]+_\d{4}-\d{2}-\d{2}\.jsonl', rel) is not None
        if path.suffix not in {'.md', '.json', '.txt', '.py', '.tsv', '.png', '.pdf', '.yaml', '.html'} and not (portable_kit or repo_tooling):
            errors.append('Unexpected non-document file: ' + rel)
        text = None
        if path.suffix in {'.md', '.json', '.txt', '.py', '.tsv', '.yaml'}:
            try:
                text = path.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                errors.append('Invalid UTF-8 text: ' + rel)
                continue
            win_path = r'(?:' + 'C' + r':\\+' + 'Users' + r'\\+|' + 'X' + r':\\+|[DE]' + r':\\+' + 'Unity)'
            if re.search(r'/' + 'Users' + r'/[^/\s<>]+/', text) or (not rel.startswith('build/sources/') and re.search(win_path, text, re.I)):
                errors.append('Unnormalized machine path: ' + rel)
        if path.suffix == '.json':
            try:
                json.loads(text)
                json_count += 1
            except ValueError as exc:
                errors.append('Invalid JSON: ' + rel + ': ' + str(exc))
        if path.suffix != '.md':
            continue
        text = text_without_fences(text)
        targets = [m[1] for m in LINK.finditer(text)] + [m[1] for m in REF.finditer(text)]
        for raw in targets:
            target = raw[1:-1] if raw.startswith('<') and raw.endswith('>') else raw
            target = re.split(r'\s+["\']', target, maxsplit=1)[0]
            if re.match(r'^(https?://|mailto:|app://|codex://|data:)', target):
                continue
            target, _, fragment = unquote(target).partition('#')
            dest = (path.parent / target).resolve() if target else path
            checked_links += 1
            if not dest.is_relative_to(BASE):
                errors.append('Link leaves package: ' + rel + ' -> ' + raw)
            elif not dest.exists():
                errors.append('Missing link: ' + rel + ' -> ' + raw)
            elif fragment and dest.suffix == '.md' and fragment not in anchors_for_file(dest):
                errors.append('Missing anchor: ' + rel + ' -> ' + raw)

    manifest = BASE / 'PackageManifest.json'
    if not manifest.is_file():
        errors.append('PackageManifest.json missing')
    else:
        data = json.loads(manifest.read_text(encoding='utf-8'))
        expected = set()
        for entry in data['files']:
            expected.add(entry['path'])
            path = BASE / entry['path']
            if not path.is_file():
                errors.append('Manifest file missing: ' + entry['path'])
                continue
            raw = path.read_bytes()
            checked_hashes += 1
            if hashlib.sha256(raw).hexdigest() != entry['sha256'] or len(raw) != entry['bytes']:
                errors.append('Hash/size mismatch: ' + entry['path'])
        # Manifest and validation report have explicit self-reference exclusions.
        actual = {p.relative_to(BASE).as_posix() for p in files}
        unlisted = actual - expected - set(data['excluded_from_self_hash'])
        if unlisted:
            errors.append('Unlisted files: ' + ', '.join(sorted(unlisted)))
    profile, profile_error = read_profile(BASE)
    if profile_error:
        errors.append(profile_error)
    errors.extend(check_routing(BASE / 'skill', profile=profile))
    return {'status': 'PASS' if not errors else 'FAIL', 'scope': 'documentation_package_only',
            'files_seen': len(files), 'hashes_checked': checked_hashes,
            'local_links_checked': checked_links, 'json_files_parsed': json_count,
            'profile': profile, 'errors': errors, 'unity_tests_run': False,
            'uses_original_workspace': False}

if __name__ == '__main__':
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result['status'] == 'PASS' else 1)
