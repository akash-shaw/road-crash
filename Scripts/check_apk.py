"""Checks finished release APKs and writes SHA256SUMS.txt beside them. Started by Build-Release.ps1.

  python Scripts/check_apk.py --version 1.0.0 --tools <Android build-tools folder> <folder> Standard Unlocked

It looks at the files themselves, never at the settings they were built from. Exit code 0: everything is right.
"""
import argparse
import hashlib
import mmap
import os
import re
import struct
import subprocess
import sys
import tempfile
import zipfile

EDITIONS = {"Standard": ("com.akashshaw.roadcrash", "ROAD CRASH"), "Unlocked": ("com.akashshaw.roadcrash.unlocked", "ROAD CRASH Unlocked")}
PERMISSIONS = {"android.permission.ACCESS_NETWORK_STATE", "android.permission.WAKE_LOCK", "android.permission.MODIFY_AUDIO_SETTINGS", "android.permission.VIBRATE"}
FORBIDDEN = re.compile(r"(?i)\.(keystore|jks|p12|pem|sav)$|thrown-away|password|/SaveGames/|UserEngine")
LIMIT = 200_000_000
problems = []


def check(what, right, found=""):
    print(f"  {'ok  ' if right else 'FAIL'} {what}{f': {found}' if found != '' else ''}")
    if not right:
        problems.append(what)


def run(tool, *args):
    done = subprocess.run([tool, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return done.returncode, done.stdout + done.stderr


def segments(library):
    """Alignment of every part of a 64-bit library that Android loads."""
    start, size, count = struct.unpack_from("<Q", library, 32)[0], *struct.unpack_from("<HH", library, 54)
    parts = [struct.unpack_from("<IIQQQQQQ", library, start + i * size) for i in range(count)]
    return [p[7] for p in parts if p[0] == 1]


def inspect(path, edition, version, tools):
    print(os.path.basename(path))
    size = os.path.getsize(path)
    check("size", size < LIMIT, f"{size:,} bytes")
    aapt, signer, align = (os.path.join(tools, t) for t in ("aapt2.exe", "apksigner.bat", "zipalign.exe"))
    package, title = EDITIONS[edition]

    _, badging = run(aapt, "dump", "badging", path)
    first = re.search(r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", badging)
    check("package", first and first[1] == package, first and first[1])
    check("version", first and first[3] == version and int(first[2]) > 1, first and f"{first[3]} ({first[2]})")
    label = re.search(r"application-label:'([^']*)'", badging)
    check("name", label and label[1] == title, label and label[1])
    check("only 64-bit ARM", re.search(r"native-code: 'arm64-v8a'\s*$", badging, re.M))
    check("not debuggable", "application-debuggable" not in badging)
    asked = set(re.findall(r"uses-permission: name='([^']+)'", badging))
    own = {p for p in asked if p.startswith(package + ".")}
    check("permissions", asked - own == PERMISSIONS, ", ".join(sorted(p.rsplit(".", 1)[1] for p in asked)))
    check("Android versions", "minSdkVersion:'26'" in badging and "targetSdkVersion:'36'" in badging, "26 to 36")

    _, manifest = run(aapt, "dump", "xmltree", "--file", "AndroidManifest.xml", path)
    check("no backup", re.search(r"allowBackup\(\w+\)=false", manifest) and "dataExtractionRules" in manifest)
    check("portrait", re.search(r"screenOrientation\(\w+\)=1\b", manifest))

    code, signature = run(signer, "verify", "--verbose", "--print-certs", path)
    print_of = re.search(r"certificate SHA-256 digest: (\w+)", signature)
    check("signature", code == 0 and "v2 scheme (APK Signature Scheme v2): true" in signature and "CN=ROAD CRASH" in signature, print_of and print_of[1])
    check("alignment of the ZIP", run(align, "-c", "-P", "16", "4", path)[0] == 0)

    with zipfile.ZipFile(path) as apk:
        names = apk.namelist()
        check("ZIP is whole", apk.testzip() is None, f"{len(names)} files")
        check("nothing private inside", not [n for n in names if FORBIDDEN.search(n)], ", ".join(n for n in names if FORBIDDEN.search(n)))
        check("game data", "assets/main.obb.png" in names and apk.getinfo("assets/main.obb.png").file_size > 50_000_000)
        # Release builds shorten the names of these files, so the table of resources says which ones they are.
        _, table = run(aapt, "dump", "resources", path)
        pictures = {n: re.search(rf"drawable/{n}\r?\n(?:.*\r?\n)*?.*?\(file\) (\S+)", table) for n in ("icon", "icon_ground", "icon_machine", "splashscreen_portrait")}
        check("icon and splash screen", all(m and m[1] in names for m in pictures.values()))
        check("no validation layers", not any("VkLayer" in n for n in names))
        with tempfile.TemporaryDirectory() as folder:
            for name in [n for n in names if n.endswith(".so")]:
                file = apk.extract(name, folder)
                with open(file, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as library:
                    check(f"{os.path.basename(name)} fits 16 KB pages", min(segments(library)) >= 16384)
                    if name.endswith("libUnreal.so"):
                        marks = [e for e in EDITIONS if library.find(f"RoadCrashEdition:{e}".encode("utf-16-le")) >= 0]
                        check("edition in the game program", marks == [edition], marks)
                        check("Shipping", library.find("RoadCrash.Autoplay".encode("utf-16-le")) < 0, "no test commands")
                        check("power-ups that end", library.find("TOOLBOX GONE".encode("utf-16-le")) >= 0)
    return print_of and print_of[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--tools", required=True)
    parser.add_argument("folder")
    parser.add_argument("editions", nargs="+", choices=EDITIONS)
    args = parser.parse_args()
    signers = set()
    for edition in args.editions:
        path = os.path.join(args.folder, f"ROAD-CRASH-v{args.version}-{edition}-arm64.apk")
        if not os.path.isfile(path):
            problems.append(path)
            print(f"  FAIL {path} is missing")
            continue
        signers.add(inspect(path, edition, args.version, args.tools))
    check("the same signature everywhere", len(signers) == 1)
    with open(os.path.join(args.folder, "SHA256SUMS.txt"), "w", newline="\n") as out:
        for name in sorted(n for n in os.listdir(args.folder) if n.endswith(".apk")):
            with open(os.path.join(args.folder, name), "rb") as f:
                line = f"{hashlib.file_digest(f, 'sha256').hexdigest()}  {name}"
            out.write(line + "\n")
            print(line)
    print(f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
