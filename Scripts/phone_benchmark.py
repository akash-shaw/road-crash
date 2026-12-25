"""Measures the Development build on a connected Android phone. Needs Python 3.9+ and ADB.

  python Scripts/phone_benchmark.py --profile Android_Unknown_Vulkan
  python Scripts/phone_benchmark.py --case "fxaa: r.Mobile.AntiAliasing=1|3" --case "no bloom: r.BloomQuality=0|3"
  python Scripts/phone_benchmark.py --cvar t.MaxFPS=0 --minutes 10

It restarts the game, waits, and records frames with Unreal's CSV profiler. Each --case changes console variables
while the game runs, then restores them (value|restore), with a baseline run before, between and after the cases, so
that heat shows up as a drifting baseline. --cvar and --profile apply at launch, through the device profile.
The phone must be unlocked. No phone setting is changed, and nothing is measured if another app comes to the front.
See Docs/PERFORMANCE.md, "Measuring on a phone".
"""
import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = os.environ.get("ROADCRASH_PACKAGE", "com.akashshaw.roadcrash")   # a test copy can have another name
SAVED = f"/sdcard/Android/data/{PACKAGE}/files/UnrealGame/RoadCrash/RoadCrash/Saved"
COLUMNS = {"game": "GameThreadTime", "render": "RenderThreadTime", "rhi": "RHIThreadTime", "gpu": "GPUTime",
           "draws": "RHI/DrawCalls", "prims": "RHI/PrimitivesDrawn", "rss_mb": "AndroidMemory/Mem_RSS",
           "cpu_mhz": "AndroidCPU/CPUFreqMHzGroup1"}


def find_adb():
    sdk = os.environ.get("ANDROID_HOME") or os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk")
    path = Path(sdk) / "platform-tools" / ("adb.exe" if os.name == "nt" else "adb")
    found = str(path) if path.is_file() else shutil.which("adb")
    return found or sys.exit("ADB was not found. Run Scripts/Set-BuildEnv.ps1 first.")


ADB = find_adb()


def shell(command, check=True):
    done = subprocess.run([ADB, "shell", command], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and done.returncode:
        sys.exit(f"adb failed: {command}\n{done.stdout}{done.stderr}")
    return done.stdout


def console(command):
    shell(f"am broadcast -a android.intent.action.RUN -e cmd '{command}'")


def require_game_in_front():
    if PACKAGE not in shell("dumpsys window | grep mCurrentFocus", check=False):
        sys.exit("The game is not in front. Unlock the phone and leave the game open; nothing more was measured.")


def keep_touching(every=2):
    """Taps an empty part of the screen, as a player would touch it. Some phones lower their screen rate without touches."""
    width, height = map(int, re.findall(r"(\d+)x(\d+)", shell("wm size"))[-1])
    while True:
        shell(f"input tap {width // 2} {int(height * .62)}", check=False)
        time.sleep(every)


def temperatures():
    text = shell("dumpsys thermalservice")
    current = text.split("Current temperatures from HAL", 1)[-1]
    skin = re.search(r"mValue=([\d.]+), mType=3\b", current)
    status = re.search(r"Thermal Status: (\d+)", text)
    return (round(float(skin[1]), 1) if skin else None, int(status[1]) if status else None)


def launch(options):
    if options.map and not options.map.startswith("/"):
        sys.exit(f"Bad map path: {options.map}. In Git Bash, set MSYS_NO_PATHCONV=1, or use PowerShell.")
    arguments = ["../../../RoadCrash/RoadCrash.uproject", *([options.map] if options.map else []),
                 "-csvGpuStats", "-csvCategories=RHI,PSOPrecacheCompiling"]
    if options.profile:
        arguments.append(f"-DeviceProfile={options.profile}")
    if options.cvar:
        arguments.append("-DPCVars=" + ",".join(options.cvar))
    line = " ".join(arguments + options.arg)
    if "'" in line:
        sys.exit("Launch arguments cannot contain a single quote.")
    shell(f"am force-stop {PACKAGE}")
    shell(f"rm -f {SAVED}/Profiling/CSV/*.csv {SAVED}/Logs/RoadCrash.log", check=False)
    begin = time.time()
    shell(f"am start -n {PACKAGE}/com.epicgames.unreal.SplashActivity --es cmdline '{line}'")
    while time.time() - begin < 30:
        if "Engine is initialized" in shell(f"grep -m1 'Engine is initialized' {SAVED}/Logs/RoadCrash.log", check=False):
            seconds = round(time.time() - begin, 1)
            time.sleep(options.warmup)
            require_game_in_front()
            return seconds
        time.sleep(0.3)
    sys.exit("The game did not start within 30 seconds.")


def cool(target, minutes=4):
    """Idles the game at 5 FPS, which keeps the screen on, until the phone's skin sensor cools down."""
    console("t.MaxFPS 5")
    begin, first = time.time(), temperatures()[0]
    while (temperatures()[0] or 0) > target and time.time() - begin < minutes * 60:
        time.sleep(5)
    require_game_in_front()
    console("t.MaxFPS 60")
    time.sleep(4)
    print(f"cooled from {first} to {temperatures()[0]} C in {time.time() - begin:.0f} s", flush=True)


def percentile(ordered, fraction):
    return ordered[min(len(ordered) - 1, int(fraction * len(ordered)))]


def capture(name, seconds, keep):
    require_game_in_front()
    before = temperatures()
    console("csvprofile start")
    time.sleep(seconds)
    require_game_in_front()
    console("csvprofile stop")
    for _ in range(20):
        time.sleep(0.5)
        if "CSV finalize time" in shell(f"tail -n 40 {SAVED}/Logs/RoadCrash.log", check=False):
            break
    remote = shell(f"ls -t {SAVED}/Profiling/CSV | head -1").strip()
    local = keep / (re.sub(r"\W+", "-", name) + ".csv")
    subprocess.run([ADB, "pull", f"{SAVED}/Profiling/CSV/{remote}", str(local)], check=True, capture_output=True)
    shell(f"rm '{SAVED}/Profiling/CSV/{remote}'")
    result = analyse(local)
    after = temperatures()
    result.update(name=name, skin_c=[before[0], after[0]], thermal=[before[1], after[1]])
    return result


def analyse(path):
    rows = list(csv.reader(path.open(encoding="utf-8", errors="replace")))
    header = max((r for r in rows if "FrameTime" in r), key=len)   # the last header row also has late columns
    meta = {rows[-1][i].strip("[]"): rows[-1][i + 1] for i in range(0, len(rows[-1]) - 1, 2)}
    values = {column: [] for column in header}
    for row in rows:
        if "FrameTime" in row or row is rows[-1]:
            continue
        for column, cell in zip(header, row):
            try:
                values[column].append(float(cell))
            except ValueError:
                pass
    frames = sorted(values["FrameTime"][2:-2])   # starting and stopping the capture disturbs the first and last
    slowest = frames[-max(1, len(frames) // 100):]
    result = {
        "frames": len(frames), "fps": round(1000 / statistics.mean(frames), 1),
        "low1_fps": round(1000 / statistics.mean(slowest), 1),
        "p50": round(percentile(frames, .50), 2), "p95": round(percentile(frames, .95), 2),
        "p99": round(percentile(frames, .99), 2), "over_18ms_pct": round(100 * sum(f > 18 for f in frames) / len(frames), 1),
        "profile": meta.get("deviceprofile"), "rhi_name": meta.get("rhiname"),
        "size": f"{meta.get('systemresolution.resx')}x{meta.get('systemresolution.resy')}",
    }
    for key, column in COLUMNS.items():
        if values.get(column):
            result[key] = round(statistics.mean(values[column]), 2)
    gpu = sorted(values.get("GPUTime") or [0])
    result["gpu_p95"] = round(percentile(gpu, .95), 2)
    passes = {c[4:]: round(statistics.mean(v), 2) for c, v in values.items() if c.startswith("GPU/") and v}
    result["gpu_passes"] = dict(sorted(((k, v) for k, v in passes.items() if v >= 0.05), key=lambda p: -p[1]))
    return result


def show(r):
    print(f"{r['name'][:26]:26} fps {r['fps']:5} low1% {r['low1_fps']:5} p50 {r['p50']:5} p95 {r['p95']:5} p99 {r['p99']:5} | "
          f"game {r.get('game', 0):5} render {r.get('render', 0):5} rhi {r.get('rhi', 0):5} GPU {r.get('gpu', 0):5} "
          f"(p95 {r['gpu_p95']:5}) | {r['size']} {r['rhi_name']} rss {r.get('rss_mb', 0):.0f} "
          f"draws {r.get('draws', 0):.0f} skin {r['skin_c'][0]}>{r['skin_c'][1]} st{r['thermal'][1]}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--profile", help="device profile to force; the phone's own if left out")
    parser.add_argument("--cvar", action="append", default=[], metavar="NAME=VALUE", help="set at launch")
    parser.add_argument("--case", action="append", default=[], metavar="'LABEL: NAME=VALUE|RESTORE, ...'")
    parser.add_argument("--console", action="append", default=[], help="console command to run once after starting")
    parser.add_argument("--map", help="for example /Game/Dev/Maps/L_DevRender")
    parser.add_argument("--arg", action="append", default=[], help="extra launch argument, as --arg=-name")
    parser.add_argument("--seconds", type=float, default=8, help="length of each recording")
    parser.add_argument("--warmup", type=float, default=6)
    parser.add_argument("--settle", type=float, default=2)
    parser.add_argument("--cool", type=float, metavar="C", help="first idle until the phone's skin is this cool")
    parser.add_argument("--minutes", type=float, help="keep the game running and record at the start of each minute")
    parser.add_argument("--touch", action="store_true", help="tap the middle of the screen every 2 seconds, as play does")
    parser.add_argument("--screenshots", action="store_true")
    parser.add_argument("--name", default="run", help="folder in Saved/Benchmarks for the results")
    options = parser.parse_args()

    keep = ROOT / "Saved" / "Benchmarks" / options.name
    keep.mkdir(parents=True, exist_ok=True)
    cases = []
    for text in options.case:
        label, _, changes = text.partition(":")
        parsed = [re.fullmatch(r"\s*([\w.]+)=([^|,]+)\|([^|,]+)\s*", c) for c in changes.split(",")]
        if not all(parsed):
            sys.exit(f"Write each case as 'label: name=value|restore': {text}")
        cases.append((label.strip(), [m.groups() for m in parsed]))

    started = launch(options)
    print(f"started in {started} s; profile and variables: {options.profile or 'automatic'} {options.cvar}", flush=True)
    if options.cool:
        cool(options.cool)
    for command in options.console:
        console(command)
        time.sleep(1)
    if options.touch:
        threading.Thread(target=keep_touching, daemon=True).start()
    results = []

    def record(name):
        results.append(capture(name, options.seconds, keep))
        show(results[-1])
        if options.screenshots:
            require_game_in_front()
            image = subprocess.run([ADB, "exec-out", "screencap", "-p"], capture_output=True, check=True).stdout
            (keep / (re.sub(r"\W+", "-", name) + ".png")).write_bytes(image)

    if options.minutes:
        begin, index = time.time(), 0
        while time.time() - begin < options.minutes * 60:
            record(f"minute {index}")
            index += 1
            time.sleep(max(0, begin + index * 60 - time.time()))
        record(f"minute {index}")
    else:
        record("baseline 0")
        for number, (label, changes) in enumerate(cases, 1):
            for name, value, _ in changes:
                console(f"{name} {value}")
            time.sleep(options.settle)
            record(label)
            for name, _, restore in changes:
                console(f"{name} {restore}")
            time.sleep(options.settle)
            if number % 3 == 0 or number == len(cases):
                record(f"baseline {number}")
    console("t.MaxFPS 5")   # lets the phone cool down between runs, without locking its screen
    (keep / "results.json").write_text(json.dumps({"started_s": started, "options": vars(options), "results": results}, indent=1))


if __name__ == "__main__":
    main()
