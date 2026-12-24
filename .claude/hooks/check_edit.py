"""PostToolUse hook: checks the file that was just written. Exit code 2 shows the problems to Claude."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "Scripts"))
import check_project  # noqa: E402

try:
    edited = Path(json.loads(sys.stdin.buffer.read().decode("utf-8"))["tool_input"]["file_path"]).resolve().relative_to(ROOT).as_posix()
except (ValueError, KeyError, TypeError):
    sys.exit(0)  # not a project file
if check_project.GENERATED.search(edited):
    sys.exit(0)  # scratch output is fine on disk; the commit check stops it later
errors, _ = check_project.run([edited])
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(2)
