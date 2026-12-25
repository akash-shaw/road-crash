"""Fast project checks. Needs only Python 3.9+ and Git.

  python Scripts/check_project.py --staged      what is about to be committed (used by the pre-commit hook)
  python Scripts/check_project.py --all         every file that Git tracks or would track
  python Scripts/check_project.py FILE [FILE]   the named files as they are on disk

Exit code 0: no errors. Exit code 1: errors found. Warnings never fail the check.
"""
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GENERATED = re.compile(
    r"(^|/)(Binaries|Intermediate|Saved|DerivedDataCache)/"
    r"|(^|/)(\.vs|\.gradle|\.cxx|__pycache__)/"
    r"|\.(apk|aab|obb|idsig|keystore|jks|p12|pfx|pem|key|pdb|dmp|blend\d+)$"
    r"|(^|/)Config/User[^/]*\.ini$|\.local\.(json|md)$|(^|/)\.env(\.(?!example)[^/]*)?$",
    re.I,
)
# Folders that may contain prebuilt files, for plugins that ship without source. Needs a .gitignore exception too.
# Example: "Plugins/SomePlugin/Binaries/"
PREBUILT = ()

LFS_TYPES = {
    ".uasset", ".umap", ".blend", ".psd", ".fbx", ".glb", ".abc", ".usdc", ".usdz", ".tga",
    ".exr", ".hdr", ".tif", ".tiff", ".mp4", ".mov", ".webm",
}
TEXT_TYPES = {
    ".ini", ".md", ".json", ".uproject", ".uplugin", ".py", ".ps1", ".sh", ".bat", ".cs", ".cpp",
    ".h", ".txt", ".xml", ".yml", ".yaml", ".toml", ".csv", ".gradle", ".properties", "",
}
SECRETS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})")),
    ("API key", re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35})")),
    ("Unreal secret", re.compile(r"^[+]?(SecurityToken|KeyStorePassword|KeyPassword)=[ \t]*\S", re.M)),
]
PERSONAL_PATH = re.compile(r"(?i)([a-z]:[\\/]{1,2}Users[\\/]{1,2}|/c/Users/|/home/|/Users/)(?!public\b|you\b|name\b|user\b)[a-z0-9][\w.-]*")
CONFLICT = re.compile(r"^(<{7}|>{7}) ", re.M)
INI_LINE = re.compile(r"^\s*($|[;#]|\[.*\]\s*$|[-+.!@*^]?[^=\s\[][^=]*=)")

# Confirmed product decisions (Docs/DECISIONS.md). Change a value here only together with that decision.
ANDROID = "/Script/AndroidRuntimeSettings.AndroidRuntimeSettings"
REQUIRED_INI = [
    (ANDROID, "PackageName", "com.akashshaw.roadcrash"),
    (ANDROID, "Orientation", "Portrait"),
    (ANDROID, "bSupportAdMob", "False"),
    (ANDROID, "bEnableGooglePlaySupport", "False"),
    ("OnlineSubsystemGooglePlay.Store", "bSupportsInAppPurchasing", "False"),
    ("/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings", "bAllowNetworkConnection", "False"),
]
PREFIXES = ("SM_", "SK_", "SKEL_", "PHYS_", "M_", "MI_", "MF_", "MPC_", "T_", "RT_", "BP_", "BPI_", "ABP_", "A_", "AM_",
            "BS_", "L_", "NS_", "NE_", "WBP_", "DA_", "DT_", "C_", "E_", "S_", "SW_", "SC_", "MS_", "IA_", "IMC_",
            "PM_", "CR_", "IK_", "RTG_", "LS_", "F_", "FF_")

errors, warnings = [], []


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def names(*args):
    return [n for n in git(*args).decode("utf-8", "replace").split("\0") if n]


def read(name, staged):
    """The file's content, empty for a folder, or None if it does not exist. Staged means as Git will commit it."""
    if not staged:
        path = ROOT / name
        return b"" if path.is_dir() else path.read_bytes() if path.is_file() else None
    try:
        return git("cat-file", "blob", f":{name}")
    except subprocess.CalledProcessError:
        return b"" if git("ls-files", "--cached", "--", f"{name}/") else None


def decode(data):
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace")
    return data.decode("utf-8-sig", "replace")


def anchors(text):
    found, fence = set(), False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fence = not fence
        match = None if fence else re.match(r"#{1,6}\s+(.*)", line)
        if match:
            title = re.sub(r"[`*]|\[|\]\([^)]*\)", "", match.group(1)).strip().lower()
            found.add(re.sub(r"[^\w\- ]", "", title).replace(" ", "-"))
    return found


def check_links(name, text, staged):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        path, _, anchor = target.partition("#")
        dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
        page = read(dest, staged)
        if page is None:
            errors.append(f"{name}: broken link to {target}")
        elif anchor and dest.endswith(".md") and anchor not in anchors(decode(page)):
            errors.append(f"{name}: no heading for link {target}")


def check_ini(name, text):
    section, values = "", {}
    for number, line in enumerate(text.splitlines(), 1):
        if not INI_LINE.match(line):
            errors.append(f"{name}:{number}: not a valid .ini line")
        if line.startswith("["):
            section = line.strip()[1:-1]
        elif "=" in line and line[:1] not in ";#":
            key, value = line.split("=", 1)
            values[section, key.strip()] = value.strip()
    if name == "Config/DefaultEngine.ini":
        for sec, key, want in REQUIRED_INI:
            got = values.get((sec, key))
            if got is None or got.lower() != want.lower():
                errors.append(f"{name}: {key} must be {want} (found {got}); see Docs/DECISIONS.md")


def check_file(name, data, staged):
    path = Path(name)
    ext = path.suffix.lower()
    if GENERATED.search(name) and not (PREBUILT and name.startswith(PREBUILT)):
        errors.append(f"{name}: generated, private or build-output file; it must not be committed")
        return
    if ext in LFS_TYPES:
        if staged and not data.startswith(b"version https://git-lfs.github.com/spec/"):
            errors.append(f"{name}: must be stored in Git LFS; check .gitattributes and run 'git lfs install'")
        if ext == ".uasset" and "/__External" not in name and name.startswith("Content/") \
                and not name.startswith(("Content/Collections/", "Content/Developers/", "Content/UI/Fonts/")) \
                and not path.name.startswith(PREFIXES):
            warnings.append(f"{name}: no type prefix; see Docs/ASSET_PIPELINE.md#naming")
        return
    if ext not in TEXT_TYPES or b"\0" in data[:4096] and data[:2] not in (b"\xff\xfe", b"\xfe\xff"):
        return
    text = decode(data)
    for label, pattern in SECRETS:
        if pattern.search(text):
            errors.append(f"{name}: possible {label}")  # never print the value
    if PERSONAL_PATH.search(text):
        errors.append(f"{name}: contains a path inside someone's user folder")
    if CONFLICT.search(text):
        errors.append(f"{name}: unresolved merge conflict")
    if ext in (".json", ".uproject", ".uplugin"):
        try:
            json.loads(text)
        except ValueError as problem:
            errors.append(f"{name}: invalid JSON: {problem}")
    elif ext == ".ini":
        check_ini(name, text)
    elif ext == ".md":
        check_links(name, text, staged)


def run(files, staged=False):
    """Checks paths relative to the project root and returns (errors, warnings)."""
    for name in files:
        data = read(name, staged)
        if data is not None:  # None: deleted
            check_file(name, data, staged)
    return errors, warnings


def main():
    args = sys.argv[1:]
    if args == ["--staged"]:
        files = names("diff", "--cached", "--name-only", "-z", "--diff-filter=ACMRT")
        run(files, staged=True)
    elif args == ["--all"]:
        files = sorted(set(names("ls-files", "-z", "--cached", "--others", "--exclude-standard")))
        run(files)
    elif args and not args[0].startswith("-"):
        files = [Path(a).resolve().relative_to(ROOT).as_posix() for a in args]
        run(files)
    else:
        print(__doc__)
        return 2
    for line in warnings:
        print("warning:", line)
    for line in errors:
        print("error:", line)
    print(f"checked {len(files)} files: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
