"""delivery_rules.py: naming rules, imported by delivery_layout_check.py and version_gate.py (no CLI).

Naming rules shared by delivery_layout_check.py and version_gate.py (one definition, so both gates agree).

bundleName: lowercase letters, digits, "_" and "." (a dot is allowed, for example raum_loc_0.21); the version
V of the delivery folder appears at the end of bundleName as 0.21, 021 or 0_21, delimited by the start of the
name or one of "_", "-" (not "." (so raum_loc_1021 and raum_loc_1.0.21 do not carry version 0.21). Bundle file name:
<bundleName>_<platform>.assetbundle with a platform token of [a-z0-9]+. The platform list is NOT fixed here
(it is chosen per project): it is passed in from RAUM_MODE.md ("Plattformen:").

Version folder: <V> or <V><sep><suffix> (folder_version): <V> is digits with dots (0.23), <sep> is " - ", "-", "_" or one
space, <suffix> is a short word of letters, digits and hyphens (sdk, core). The version is the leading token; every gate
compares that token only. Anything else after the version is not a version folder.
"""
import re

BUNDLE_BASE = re.compile(r"^[a-z0-9][a-z0-9_.]*$")
PLATFORM = re.compile(r"^[a-z0-9]+$")


VERSION_FOLDER = re.compile(r"^(?P<v>\d+(?:\.\d+)+)(?:(?: - |-|_| )[A-Za-z0-9][A-Za-z0-9-]{0,19})?$")


def folder_version(name):
    """Leading version token of a delivery folder name ('0.23 - sdk' -> '0.23'); None if the name is no version folder."""
    match = VERSION_FOLDER.match(name)
    return match.group("v") if match else None


def version_tokens(version):
    return {version, version.replace(".", ""), version.replace(".", "_")}


def has_version(bundle_name, version):
    tokens = "|".join(re.escape(t) for t in sorted(version_tokens(version), key=len, reverse=True))
    return re.search(r"(?:^|[_\-])(?:%s)$" % tokens, bundle_name.lower()) is not None


def bundle_filename(bundle_name, platform):
    return "%s_%s.assetbundle" % (bundle_name, platform)


def split_bundle_filename(filename):
    """'raum_loc_0.21_android.assetbundle' -> ('raum_loc_0.21', 'android'); None if it does not fit the pattern."""
    if not filename.endswith(".assetbundle") or "_" not in filename:
        return None
    base, platform = filename[:-len(".assetbundle")].rsplit("_", 1)
    if BUNDLE_BASE.match(base) and PLATFORM.match(platform):
        return base, platform
    return None
