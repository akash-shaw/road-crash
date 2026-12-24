"""PreToolUse hook: stops Git commands that can lose work, and asks before other risky ones.

This catches accidents. It is not a security boundary.
"""
import json
import re
import sys

DENY = [
    (r"push\b.*\s(-[a-z]*f[a-z]*|--force\S*|--mirror)(\s|$)", "Force-pushing is not allowed in this project."),
    (r"push\b.*\s(\+\S+|--delete|-d|:\S+)(\s|$)", "Do not overwrite or delete remote branches."),
    (r"(commit|push|merge)\b.*\s--no-verify(\s|$)", "Fix what the hook reports instead of skipping it."),
    (r"commit\b.*\s-[a-z]*n[a-z]*(\s|$)", "Fix what the hook reports instead of skipping it."),
    (r"(add|stage)\b.*\s(-A|--all|-u|--update|\.|\*|:/)(\s|$)", "Stage files by name; see Docs/GIT_WORKFLOW.md."),
    (r"commit\b.*\s(-[b-z]*a[a-z]*|--all)(\s|$)", "Stage files by name, then commit; see Docs/GIT_WORKFLOW.md."),
]
ASK = [
    (r"push\b", "Pushing needs the owner's approval."),
    (r"reset\b.*\s--(hard|merge|keep)\b", "This discards local changes."),
    (r"clean\b.*\s(-\w*f\w*|--force)", "This deletes untracked files."),
    (r"(checkout|switch)\b.*\s(-f|--force|--discard-changes|--|\.)(\s|$)", "This discards local changes."),
    (r"restore\b(?!.*\s(--staged|-S)(\s|$))", "This discards local changes."),
    (r"restore\b.*\s(--worktree|-W)(\s|$)", "This discards local changes."),
    (r"branch\b.*\s(-D|--delete\s+--force)(\s|$)", "This deletes a branch that may not be merged."),
    (r"stash\s+(drop|clear)\b", "This deletes stashed work."),
    (r"(rebase|filter-branch|filter-repo)\b", "This rewrites history."),
    (r"commit\b.*\s--amend\b", "This rewrites the last commit."),
    (r"(reflog\s+(expire|delete)|update-ref\s+-d|gc\b.*--prune)", "This can make lost commits unrecoverable."),
    (r"worktree\s+remove\b.*\s(-f|--force)", "This can delete uncommitted work."),
    (r"lfs\s+(prune|migrate|unlock\b.*(-f|--force))", "This removes or rewrites LFS data, or breaks a lock."),
]


def strip_text(command):
    """Removes quoted text and heredocs, so a commit message cannot look like a command.

    A quoted word without spaces is kept, because it may be an option or a path.
    """
    command = re.sub(r"@(['\"])\r?\n.*?\r?\n\1@", " Q ", command, flags=re.S)
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1([^\n]*)\n.*?\n\s*\2(?=\s|\)|$)", r" \3 ", command, flags=re.S)
    command = re.sub(r"(\\|`)\r?\n", " ", command)
    return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", lambda m: "Q" if re.search(r"\s", m[0]) else m[0][1:-1], command)


def verdict(command):
    result = None
    for part in re.split(r"&&|\|\||[;|&\n(){}`]", strip_text(command)):
        match = re.match(r"\s*(?:\w+=\S*\s+)*(?:\S*[\\/])?git(?:\.exe)?\s+((?:-[cC]\s+\S+\s+|--?\S+\s+)*)(.*)", part)
        if not match:
            continue
        rest = match.group(2)
        for pattern, reason in DENY:
            if re.match(pattern, rest):
                return "deny", reason
        for pattern, reason in ASK:
            if re.match(pattern, rest):
                result = "ask", reason
    return result


if __name__ == "__main__":
    try:
        found = verdict(json.loads(sys.stdin.buffer.read().decode("utf-8"))["tool_input"]["command"])
    except (ValueError, KeyError, TypeError):
        sys.exit(0)
    if found:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": found[0],
            "permissionDecisionReason": found[1],
        }}))
