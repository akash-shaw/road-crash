# Working with AI agents

How Claude Code is set up for this project. It works in the VS Code extension and in the terminal.

## What loads, and when

| Part | Loaded |
|---|---|
| `CLAUDE.md` | Every session and every project agent |
| Names and descriptions of agents and skills | Every session |
| `.claude/rules/` | When Claude opens a matching file: C++ source, configuration, or documentation |
| `.claude/skills/` | When the task matches, or when you type `/` and the name |
| `.claude/agents/` | In a separate context, when work is handed over |
| `Docs/` | When a task needs them |

A new session reads `CLAUDE.md`, then `PROGRESS.md`, then what the task needs. The repository is the memory. Claude's personal memory on one computer must not hold the only copy of a project fact.

## Roles

The main conversation is the lead. It talks to the owner, makes design decisions, updates the documents, integrates and commits.

| Agent | Does | Can change files |
|---|---|---|
| `unreal-engineer` | C++, Blueprint, systems, camera, input, UI | Yes |
| `asset-artist` | Models, materials, rigs, animation, effects, sound import | Yes |
| `android-performance-engineer` | APKs, phones, build failures, profiling | Yes |
| `qa-tester` | Tests other people's work | Told not to; it has a terminal and editor tools |
| `reviewer` | Reviews code, configuration, documents and plans | No |
| `researcher` | Answers questions from source and the web | No |

## From request to report

1. The lead uses the `start-task` skill: outcome, existing work, checks, risks, ownership.
2. It does small or connected work itself.
3. It hands over a part when the part is independent, when a large search would fill the main context, or when a fresh reviewer is worth it.
4. Each agent gets a goal, the files it owns, whether it may use the live editor or Blender, what to read, and what to return. It does not get the conversation.
5. The lead reads the real changes, not only the agent's summary, and integrates one part at a time.
6. A substantial change goes to `reviewer`, and to `qa-tester` if behaviour changed. The lead fixes what they find and tests again.
7. The lead uses the `finish-task` skill: checks, documents, diff, commit, report.

### Ownership

- A file or asset has one owner at a time. If two parts need the same file, do them one after the other.
- Only the lead edits `Docs/`, `Config/`, `RoadCrash.uproject` and `.claude/`, unless it hands one over by name.
- Only the lead commits.
- Agents cannot start other agents.
- Use a Git worktree for parallel code or document work only. Do not use one for assets: it copies every asset, and binary changes cannot be merged. Worktrees start from the current local commit. In worktrees that Claude Code creates, assets may be small text pointers instead of real files. That is fine for text work.

## Heavy work

This applies to a computer with 16 GB of RAM and 4 GB of video memory.

| Light | Heavy |
|---|---|
| Documents, research, review, small code edits, planning | Compiling C++ or shaders, cooking, packaging, Blender rendering, large imports, profiling |

- Normally one helper runs beside the lead. Two is the limit in `.claude/settings.json`, and the second must be light work.
- One heavy job at a time. While it runs, helpers do only light work. Profile with nothing else running.
- Run `Scripts/Test-MachineReady.ps1 -For Compile` (or `Package`, `Render`, `Editor`, `Import`) first. If it is not ready, wait, or ask the owner to close something. Never close a program you did not start.
- An open Unreal Editor uses about 3.5 GB, which is usually too much to have open during Android packaging.

## Live editors

| Server | Set up in | Address |
|---|---|---|
| Unreal | `.mcp.json`, shared | `127.0.0.1:8000`, served by the open editor |
| Blender | Each user's own Claude Code settings | Local, through the add-on in the open Blender |

- One agent at a time for each program. The lead decides which.
- Keep both on localhost. Do not forward their ports or add them to a remote service. Unreal's Python tool can run any code on the computer, so anyone who reaches the port has the same access.
- Claude Code asks each person once to approve the Unreal server.
- Installing from Fab and using Blender's paid generators or cloud rendering always ask for confirmation. Unreal's shell tool is blocked, so that commands go through Claude Code's own permissions.

### Epic's terms for AI tools

Unreal's MCP plugin prints this when it starts: data sent to an AI service is Licensed Technology under the Unreal Engine EULA, and you must make sure that the provider does not use it for training. It refers to Section 6(e).

**Not verified.** Two things need the owner:

- **Provider settings.** Check in the Claude account's privacy settings that conversations are not used for training. The repository cannot show this.
- **The current EULA.** News reports say that Epic relaxed its AI terms in October 2026, and one unofficial reading says that engine source code still may not be sent to hosted AI services. Epic's page could not be read automatically. Read [the EULA](https://www.unrealengine.com/eula/unreal) before relying on either claim. Until then, agents should read engine source only when documentation does not answer the question, and never copy it into the project.

## Automatic checks

| Check | When | Effect |
|---|---|---|
| `guard_git.py` | Before a Git command | Blocks force pushes, skipped hooks, and staging everything. Asks before a push, and before commands that discard work or rewrite history |
| `check_edit.py` | After Claude edits a file | Tells Claude about broken JSON, `.ini` lines, links, secrets or personal paths |
| Permission rules | Always | Ask before a push. Block reading `Config/User*.ini` and editing binary or generated files as text |
| Pre-commit hook | Each commit, by anyone | See [GIT_WORKFLOW.md](GIT_WORKFLOW.md#keeping-files-out-of-git) |

They prevent accidents; they are not a security boundary. None of them commits, pushes, deletes or starts a build. They need Python 3 as `python`. Without it, Claude's two checks do nothing, and the pre-commit hook stops the commit.

## Features left out

| Feature | Reason |
|---|---|
| Agent teams | Experimental and off by default. The same work is done with agents that report to the lead |
| Agents that start agents | Makes cost and ownership hard to follow |
| Project memory for each agent | Would create a second place for project facts |
| Hooks that build, test or commit | Slow or surprising. The skills say when to do these |
| Rules for `Content/` and `SourceArt/` | Rules load when Claude opens a file directly. Assets are changed through the editors, so their standards are in skills |

## Changing this setup

Add an agent or skill only when the same need has come up more than once and no existing one fits. Then:

```powershell
claude plugin validate .claude/agents --strict
claude plugin validate .claude/skills --strict
python Scripts/check_project.py --all
```

Start a new conversation to load changed agents and settings. Type `/hooks`, `/skills` or `/permissions` to see what is active.
