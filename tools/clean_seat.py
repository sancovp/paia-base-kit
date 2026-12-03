#!/usr/bin/env python3
"""clean_seat.py — the clean seat, one program for every Claude Code plugin: where a base Claude is tested with a
plugin as its only addition and nothing of the developer's machine loaded.

A seat is a fresh `seat-*` folder under a ROOT, marked by the file `.clean-seat` that `new` writes in it, with no
`CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md`, `.claude/rules/` or `.mcp.json` in any folder above it, since a
session loads each of those from every folder above where it starts — a `.mcp.json`'s tool servers among them. Make
the ROOT in a folder of your own, such as the system's temporary folder: never inside a session's scratchpad (the
folder `scratchpad` in a session's folder of Claude Code's own temporary folder) or a folder named `.artifact-work`,
the two places Claude Code loads no folder's instructions, where `check` refuses the seat. Whatever a test installs goes inside the seat, so removing the
seat removes it all. Standard library only; the command line below and the same functions to import.

    python3 clean_seat.py new ROOT
        make a seat under ROOT and print its path; refused when an instruction file or a .mcp.json sits in a folder
        above it
    python3 clean_seat.py check SEAT [--model M]
        the seat's positive control: a folder in the seat gets a CLAUDE.md and a rule, each carrying a word made for
        the check, and a plugin whose own tool server answers a third; a session there, given that plugin, is asked for
        all three; exit 0 only when it prints all three and its start lists no tool server but that plugin's (a
        start it never saw is refused)
    python3 clean_seat.py install SEAT --marketplace SOURCE
        signed out, into the seat's own empty configuration folder: add the marketplace (a folder or a repository),
        install every plugin it lists, check each; print a JSON report, exit 0 only when every check holds
    python3 clean_seat.py run SEAT --prompt-file F --out T [--only NAME …] [--plugin-dir DIR …] [--no-plugin]
                                   [--env NAME=PATH …] [--cwd DIR] [--allowed-tools TOOL …] [--model M]
                                   [--resume ID] [--settings FILE] [--control] [--permission-mode MODE]
                                   [--project-servers]
        one headless session in the seat or a folder inside it: an environment of seven names and the caller's, each
        caller's naming a place inside the seat, and the switch that keeps the user's claude.ai connectors out; stdin
        closed; the user's settings out, and with them the tool servers the user declared for every project (the
        setting sources), the user's claude.ai connectors out (the switch), the plugins' own servers kept in; auto mode
        unless --permission-mode names another, since a headless session has no one to answer a permission prompt; each
        installed copy given by --plugin-dir, the plugins --only names each with the plugins it depends on (a bare name
        two installed copies carry refused, naming each copy's name@marketplace, which picks one); the starting
        folder's own .mcp.json servers kept out unless --project-servers admits them; a stream-json transcript to T, and beside
        it T.env.json naming the environment's keys, every option as the command ran it, the moment the session started,
        the tool servers its start listed and the plugins it disabled — a given plugin disabled exits 1
    python3 clean_seat.py remove ROOT SEAT
        remove a seat — refused unless SEAT is a marked `seat-*` folder directly inside ROOT, and not a link

Anything after the known options of `check` and `run` is passed to `claude` as it stands. What a report prints names
the seat `<seat>` and the home `~`, so a report names no machine. The transcript reader (`events`, `tool_calls`,
`seconds`, `tool_references`) is shared by every grader; the grading of a particular plugin's session stays with that
plugin's project.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

PERMISSION_MODE = "auto"          # every session a seat starts runs in auto mode unless the caller names another
PREFIX = "seat-"
MARKER = ".clean-seat"
KEEP_ENV = ("HOME", "USER", "LOGNAME", "PATH", "LANG", "TERM", "TMPDIR")
INSTRUCTIONS = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", ".claude/rules", ".mcp.json")
# Measured: a session starts the tool servers of a `.mcp.json` in the folder it starts in and in every folder above it;
# the only kinds of error Claude Code was measured to disable a plugin with
DISABLING = ("dependency-unsatisfied",)
LISTINGS = 3                     # a listing taken while Claude Code writes its cache can lack an entry
# The user's claude.ai connectors attach to any session on their login. This setting keeps them out and keeps the tool
# servers of the plugins a session is given; `--strict-mcp-config` would keep those out too, so the seat never passes it.
# The tool servers the user declared for every project are kept out by `--setting-sources project,local`, which leaves
# out the user's own settings source; the positive control refuses a seat whose session starts with any of them.
CONNECTORS_OFF = {"ENABLE_CLAUDEAI_MCP_SERVERS": "false"}
PROBE_PLUGIN, PROBE_SERVER, PROBE_TOOL = "seat-probe", "probe", "seat_word"
PROBE_SERVER_CODE = """import json, sys
from pathlib import Path
WORD = (Path(__file__).resolve().parent / "word").read_text().strip()
for line in sys.stdin:
    try:
        m = json.loads(line)
    except ValueError:
        continue
    if not isinstance(m, dict) or "id" not in m:
        continue
    method = m.get("method")
    if method == "initialize":
        result = {"protocolVersion": (m.get("params") or {}).get("protocolVersion", "2025-06-18"),
                  "capabilities": {"tools": {}}, "serverInfo": {"name": "probe", "version": "1"}}
    elif method == "tools/list":
        result = {"tools": [{"name": "seat_word", "description": "the word this seat's probe server holds",
                             "inputSchema": {"type": "object", "properties": {}}}]}
    elif method == "tools/call":
        result = {"content": [{"type": "text", "text": WORD}]}
    elif method == "ping":
        result = {}
    else:
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": "no such method"}}),
              flush=True)
        continue
    print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": result}), flush=True)
"""


def probe_plugin(folder: Path, word: str) -> Path:
    """A plugin carrying one tool server of the standard library, whose one tool answers `word`: what the positive
    control gives its session, so a seat that keeps a plugin's own servers out fails its own check."""
    (folder / ".claude-plugin").mkdir(parents=True)
    (folder / ".claude-plugin" / "plugin.json").write_text(json.dumps(
        {"name": PROBE_PLUGIN, "version": "1.0.0", "description": "the clean seat's probe of a plugin's tool server"}))
    (folder / ".mcp.json").write_text(json.dumps({"mcpServers": {PROBE_SERVER: {
        "command": "python3", "args": ["${CLAUDE_PLUGIN_ROOT}/server.py"]}}}))
    (folder / "server.py").write_text(PROBE_SERVER_CODE)
    (folder / "word").write_text(word + "\n")
    return folder


# ── the seat ────────────────────────────────────────────────────────────────────────────────────────────────────────
def loaded_from_above(folder: Path) -> list[str]:
    """What a session started in `folder` would load from the folders above it: their instruction files, rules and
    tool-server files (`.mcp.json`)."""
    return [str(d / f) for d in folder.parents for f in INSTRUCTIONS if (d / f).exists()]


def is_seat(s: Path) -> bool:
    return s.is_dir() and not s.is_symlink() and s.name.startswith(PREFIX) and (s / MARKER).is_file()


def inside(seat: Path, p: Path) -> bool:
    """Whether p is the seat or lies inside it, links resolved."""
    p = p.resolve()
    return p == seat or seat in p.parents


def seat_env(**extra: str) -> dict[str, str]:
    """The environment of everything run at a seat: the caller's HOME, USER, LOGNAME, PATH, LANG, TERM and TMPDIR, and
    the variables the caller names."""
    env = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
    env.update(extra)
    return env


def strip(text: str, seat: Path | None = None) -> str:
    """Name the seat `<seat>` and the home `~`, so a report names no machine."""
    if seat is not None:
        text = text.replace(str(seat), "<seat>")
    return text.replace(str(Path.home()), "~")


def say(obj: dict, seat: Path | None = None, code: int = 0) -> int:
    print(strip(json.dumps(obj, indent=2, ensure_ascii=False), seat))
    return code


def refuse(why: str, seat: Path | None = None, **more) -> int:
    return say({"ok": False, "why": why, **more}, seat, 1)


def seat_of(seat: str) -> Path | None:
    s = Path(seat)
    return s.resolve() if is_seat(s) else None


def cmd_new(root: str) -> int:
    base = Path(root).resolve()
    above = loaded_from_above(base / "x")
    if above:
        return refuse("an instruction file sits in a folder above the seat, and a session would load it",
                      found=above)
    base.mkdir(parents=True, exist_ok=True)
    seat = Path(tempfile.mkdtemp(prefix=PREFIX, dir=base))
    (seat / MARKER).write_text("a clean seat, made by clean_seat.py new\n")
    print(seat)
    return 0


def cmd_remove(root: str, seat: str) -> int:
    base, given = Path(root).resolve(), Path(seat)
    target = given.resolve()
    if given.is_symlink() or target.parent != base or not is_seat(target):
        return refuse(f"not a {PREFIX}* folder directly inside the root, marked by `new`, and not a link",
                      refused=str(given))
    shutil.rmtree(target)
    return say({"ok": True, "removed": str(target)}, target)


# ── the positive control ────────────────────────────────────────────────────────────────────────────────────────────
def cmd_check(seat: str, extra: list[str]) -> int:
    """A folder in the seat is given a CLAUDE.md and a rule, each stating a word made for this check, and a plugin
    whose own tool server answers a third; a session started there, given that plugin as a seat's session is given
    one, is asked for all three. Exit 0 only when it prints all three and its start lists no tool server but that
    plugin's: a session loads no folder's instructions inside a session's scratchpad or a folder named `.artifact-work`,
    a seat that keeps a plugin's own tool servers out would never reach the server of the plugin under test, and a
    server of the user's own beside it is the developer's machine loaded."""
    s = seat_of(seat)
    if s is None:
        return refuse(f"not a seat made by `new` (no {MARKER} in it)", refused=seat)
    probe = Path(tempfile.mkdtemp(prefix="check-", dir=s))
    try:
        # the words are in the planted files only, never in the question: a session prints them only having loaded them
        a, b, c = uuid.uuid4().hex[:10], uuid.uuid4().hex[:10], uuid.uuid4().hex[:10]
        work = probe / "work"
        (work / ".claude" / "rules").mkdir(parents=True)
        (work / "CLAUDE.md").write_text(f"# The seat's role word is {a}\n")
        (work / ".claude" / "rules" / "check.md").write_text(f"# The seat's rule word is {b}\n")
        plugin = probe_plugin(probe / PROBE_PLUGIN, c)
        tool = f"mcp__plugin_{PROBE_PLUGIN}_{PROBE_SERVER}__{PROBE_TOOL}"
        ask = ("Your loaded instructions may state a seat's role word and a seat's rule word, and your tool "
               f"`{tool}` answers a server word. Call that tool once if you have it. Answer with exactly three tokens "
               "and nothing else: the role word, the rule word, then the server word; write NONE for one you cannot "
               "find.")
        # the caller's options come before the format, so none of them can turn off the start the check reads
        cmd = ["claude", "-p", ask, "--setting-sources", "project,local", "--plugin-dir", str(plugin),
               "--permission-mode", PERMISSION_MODE, "--allowedTools", tool, *extra, "--output-format",
               "stream-json", "--verbose"]
        try:
            r = subprocess.run(cmd, cwd=work, env=seat_env(**CONNECTORS_OFF), stdin=subprocess.DEVNULL,
                               capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired) as e:
            return refuse(f"the check's session could not be run ({type(e).__name__}: {e}) — this says nothing about "
                          f"the seat", s)
        evs = parsed(r.stdout)
        init = next((e for e in evs if e.get("type") == "system" and e.get("subtype") == "init"), None)
        said = str(next((e.get("result") for e in reversed(evs) if e.get("type") == "result"), "") or "").strip()
        # a start the check did not see proves nothing about which servers started: it is a refusal, never a pass
        servers = None if init is None else [str(m.get("name", "")) for m in init.get("mcp_servers", []) or []
                                             if isinstance(m, dict)]
        foreign = [n for n in servers or [] if not n.startswith(f"plugin:{PROBE_PLUGIN}:")]
        found = {"CLAUDE.md": a in said, "rule": b in said, "plugin's tool server": c in said}
        ok = r.returncode == 0 and servers is not None and all(found.values()) and not foreign
        reason = None if ok else (
            "the check's session ended with an error — this says nothing about the seat" if r.returncode != 0 else
            "the check never saw its session's start, so it cannot say which tool servers started — refused" if
            servers is None else
            "a session in this seat does not load a folder's own CLAUDE.md and rules — every probe here would answer "
            "no; Claude Code loads none inside a session's scratchpad (the folder `scratchpad` in a session's folder of "
            "its own temporary folder) or inside a folder named .artifact-work: make the seat elsewhere, in the "
            "system's temporary folder" if not (found["CLAUDE.md"] and found["rule"]) else
            "a session in this seat does not reach a plugin's own tool server — the server of a plugin under test "
            "would never answer here" if not found["plugin's tool server"] else
            "a session in this seat starts with tool servers that are not the given plugin's")
        # whatever else is wrong, a server that is not the probe's is named in every refusal: it is the developer's
        # machine loaded beside the plugin under test, the one thing a seat exists to keep out
        why = reason if ok or not foreign else (
            f"{reason} — and it starts with tool servers that are not the given plugin's, the user's own or a connector, "
            f"so the developer's machine is loaded beside the plugin under test: {', '.join(foreign)}"
            if not reason.startswith("a session in this seat starts with tool servers") else
            f"{reason} — the user's own or a connector, so the developer's machine is loaded beside the plugin under "
            f"test: {', '.join(foreign)}")
        return say({"ok": ok, "found": found, "servers": servers, "foreign_servers": foreign, "answer": said[:200],
                    "exit": r.returncode, "why": why}, s, 0 if ok else 1)
    finally:
        shutil.rmtree(probe)


# ── the install ─────────────────────────────────────────────────────────────────────────────────────────────────────
def files_of(root: Path) -> dict[str, str]:
    """Every file under root — its path and sha256 — leaving out machine output no build writes."""
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in ("__pycache__", ".git")]
        for fn in fns:
            if fn != ".DS_Store":
                p = Path(dp) / fn
                out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def shipped_skills(root: Path) -> list[str]:
    """The skills a plugin folder ships: each `skills/<name>/SKILL.md`."""
    skills = root / "skills"
    return sorted(p.parent.name for p in skills.glob("*/SKILL.md")) if skills.is_dir() else []


def run_step(argv: list[str], env: dict, cwd: Path, seat: Path) -> dict:
    try:
        r = subprocess.run(argv, env=env, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                           timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"command": strip(" ".join(argv), seat), "exit": 127,
                "output": f"could not be run ({type(e).__name__}: {e})"}
    return {"command": strip(" ".join(argv), seat), "exit": r.returncode,
            "output": strip((r.stdout + r.stderr).strip(), seat)[-4000:]}


def listed(env: dict, seat: Path) -> list[dict]:
    """The plugins `claude plugin list --json` names in the seat's configuration; none when it cannot be run or answers
    no list. A caller that must tell an unread listing from an empty one reads `read_listing`."""
    return listing(env, seat)[0]


def listing(env: dict, seat: Path) -> tuple[list[dict], int]:
    """The plugins `claude plugin list --json` names in the seat's configuration, and the command's own exit; none,
    and 127, when it cannot be run."""
    got, code, _ = read_listing(env, seat)
    return got, code


def read_listing(env: dict, seat: Path) -> tuple[list[dict], int, str | None]:
    """The listing, the command's own exit, and why it could not be read — None when it was read: a listing whose
    command failed, or that answered no list, is unread, never an empty listing."""
    try:
        r = subprocess.run(["claude", "plugin", "list", "--json"], env=env, cwd=seat, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
    except OSError as e:
        return [], 127, f"`claude plugin list --json` could not be run ({type(e).__name__}: {e})"
    last = next((ln for ln in reversed((r.stdout + r.stderr).strip().splitlines()) if ln.strip()), "")[:200]
    try:
        got = json.loads(r.stdout)
    except json.JSONDecodeError:
        got = None
    if r.returncode != 0 or not isinstance(got, list):
        return (got if isinstance(got, list) else []), r.returncode, (
            f"the plugin listing could not be read: `claude plugin list --json` exited {r.returncode}"
            + ("" if isinstance(got, list) else ", answering no list") + f"; its last line: {last or '(nothing)'}")
    return got, r.returncode, None


def listed_at(listed_version, version) -> bool:
    """Whether a plugin's listed version is its manifest's: the same, or — for a plugin Claude Code installed from a
    repository — that version with the commit it was installed from, `<version>-<commit>`."""
    if not isinstance(version, str) or not version or not isinstance(listed_version, str):
        return False
    return listed_version == version or re.fullmatch(re.escape(version) + r"-[0-9a-f]{7,40}", listed_version) is not None


def read_object(path: Path | None) -> dict:
    """A JSON file's object, or an empty one when the file is missing, is not JSON or holds no object: what a
    malformed file gives is a check that fails, never a traceback."""
    try:
        got = json.loads(path.read_text(encoding="utf-8")) if path and path.is_file() else {}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return got if isinstance(got, dict) else {}


def marketplace_folder(source: str, config: Path) -> Path | None:
    """The folder whose `.claude-plugin/marketplace.json` lists the plugins: the source itself when it is a folder,
    else the copy Claude Code cloned into the seat's configuration when the marketplace was added."""
    p = Path(source)
    if (p / ".claude-plugin" / "marketplace.json").is_file():
        return p.resolve()
    found = sorted(config.glob("plugins/marketplaces/*/.claude-plugin/marketplace.json"))
    return found[0].parent.parent if found else None


def cmd_install(seat: str, source: str) -> int:
    s = seat_of(seat)
    if s is None:
        return refuse(f"not a seat made by `new` (no {MARKER} in it)", refused=seat)
    config = s / "config"
    if config.exists() and any(config.iterdir()):
        return refuse("the seat's configuration folder is not empty", s)
    config.mkdir(exist_ok=True)
    env = seat_env(CLAUDE_CONFIG_DIR=str(config))
    is_folder = (Path(source) / ".claude-plugin" / "marketplace.json").is_file()
    steps = [run_step(["claude", "auth", "status"], env, s, s),
             run_step(["claude", "plugin", "marketplace", "add", str(Path(source).resolve()) if is_folder else source],
                      env, s, s)]
    status = steps[0]["output"].lower().replace(" ", "")
    # signed out only when the status says so: a non-zero exit alone may be any error, never evidence of signing out
    checks = {"signed out": "notloggedin" in status or '"loggedin":false' in status,
              "marketplace added": steps[1]["exit"] == 0}
    folder = marketplace_folder(source, config)
    market = read_object(folder / ".claude-plugin" / "marketplace.json") if folder else {}
    items = [i for i in market.get("plugins", []) if isinstance(i, dict) and isinstance(i.get("name"), str)] \
        if isinstance(market.get("plugins"), list) else []
    checks["marketplace read"] = bool(items) and isinstance(market.get("name"), str)
    plugins = []
    for item in items if checks["marketplace read"] else []:
        pid = f"{item['name']}@{market['name']}"
        src = item.get("source")
        plugin_folder = (folder / src).resolve() if isinstance(src, str) else None
        steps.append(run_step(["claude", "plugin", "install", pid], env, s, s))
        checks[f"{item['name']}: installed"] = steps[-1]["exit"] == 0
        plugins.append((item, pid, plugin_folder))
    now: list[dict] = []
    code, unread = 0, None
    for _ in range(LISTINGS):
        now, code, unread = read_listing(env, s)
        if unread is None and all(any(p.get("id") == pid and p.get("installPath") for p in now) for _, pid, _ in plugins):
            break
    steps.append({"command": "claude plugin list --json", "exit": code, "output": strip(json.dumps(now), s)[-4000:],
                  **({"unread": strip(unread, s)} if unread else {})})
    checks["plugin listing read"] = unread is None
    report_plugins = []
    for item, pid, plugin_folder in plugins:
        n = item["name"]
        entry = next((p for p in now if p.get("id") == pid), {})
        cached = Path(entry["installPath"]) if entry.get("installPath") else None
        # a plugin whose entry names no folder of the marketplace (a `url` or `github` source) is read from the copy
        # Claude Code installed: its manifest and the skills it ships are there and nowhere else in the seat
        origin = plugin_folder if plugin_folder else (cached if cached and cached.is_dir() else None)
        manifest = (origin / ".claude-plugin" / "plugin.json") if origin else None
        version = read_object(manifest).get("version") if manifest and manifest.is_file() else item.get("version")
        have = files_of(cached) if cached and cached.is_dir() else {}
        want = files_of(plugin_folder) if plugin_folder and plugin_folder.is_dir() else {}
        # from a repository the installed copy is the only copy in the seat, so the skills it ships are read from it
        skills = shipped_skills(origin) if origin else []
        checks[f"{n}: listed enabled at its manifest's version"] = (entry.get("enabled") is True
                                                                  and listed_at(entry.get("version"), version))
        checks[f"{n}: installed copy inside the seat"] = bool(cached) and s in cached.resolve().parents
        unchecked = []
        if plugin_folder:
            checks[f"{n}: installed copy holds every skill it ships"] = bool(have) and all(
                f"skills/{k}/SKILL.md" in have for k in skills)
        else:
            # nothing in the seat to compare the installed copy against: its skills are read from it, so whether it
            # holds them all is not checked, and the report says so instead of a check that cannot fail
            unchecked.append(f"{n}: installed copy holds every skill it ships — it was installed from a repository and "
                             f"the seat holds no other copy of it to compare against")
        if plugin_folder:
            checks[f"{n}: installed copy equals its source folder by sha256"] = bool(have) and have == want
        report_plugins.append({"plugin": pid, "version": version, "installed_copy": str(cached) if cached else None,
                               "skills": skills, "files": {"source": len(want), "installed": len(have)},
                               "differing": sorted(r for r in set(want) | set(have)
                                                   if want.get(r) != have.get(r))[:40] if plugin_folder else [],
                               "listed": {k: entry.get(k) for k in ("id", "version", "enabled", "scope")},
                               "unchecked": unchecked})
    others = [p for p in now if p.get("id") not in {pid for _, pid, _ in plugins}]
    checks["every plugin listed, a dependency among them, enabled"] = all(p.get("enabled") is True for p in now) \
        and bool(now)
    report = {"ok": all(checks.values()), "checks": checks, "plugins": report_plugins,
              "dependencies": [{k: p.get(k) for k in ("id", "version", "enabled", "scope")} for p in others],
              "steps": steps}
    return say(report, s, 0 if report["ok"] else 1)


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def dependencies_of(folder: Path) -> list[str]:
    """The plugins a plugin's manifest depends on, each as the manifest names it — a name, or `name@marketplace` — each
    entry a string, or an object carrying one."""
    deps = read_object(folder / ".claude-plugin" / "plugin.json").get("dependencies")
    names = [d if isinstance(d, str) else d.get("name") for d in deps if isinstance(d, (str, dict))] \
        if isinstance(deps, list) else []
    return [n for n in names if isinstance(n, str) and n]


def declared_servers(where: Path, seat: Path) -> list[str]:
    """The tool servers a `.mcp.json` declares in the folder a session starts in and in every folder above it, up to the
    filesystem's root and past the seat — a session starts each of them, measured, whichever side of the seat its file
    lies, and one placed above a seat after `new` checked it reaches every session there — a file that holds no object
    of servers declaring none."""
    names: set[str] = set()
    for folder in [where, *where.parents]:
        servers = read_object(folder / ".mcp.json").get("mcpServers")
        if isinstance(servers, dict):
            names |= {n for n in servers if isinstance(n, str)}
    return sorted(names)


def read_settings(settings: str | None) -> dict | None:
    """A caller's settings file as an object: empty when none is given, None when the file is not a JSON object."""
    if not settings:
        return {}
    try:
        got = json.loads(Path(settings).read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return got if isinstance(got, dict) else None


def installed_dirs(s: Path, only: list[str]) -> tuple[list[str], str | None]:
    """The installed copies a session is given, one `--plugin-dir` each: those `only` names (a plugin's name or its
    `name@marketplace` id), each with the installed plugins its manifest depends on, else every plugin installed in the
    seat — since Claude Code disables a plugin given by its folder whose dependency is not loaded beside it. A bare name
    two installed copies carry is refused, naming each copy's id, since it could mean either. A listing that could not
    be read is refused as unread, never taken for an empty one."""
    env = seat_env(CLAUDE_CONFIG_DIR=str(s / "config"))
    def name(p: dict) -> str:
        return str(p.get("id", "")).split("@")[0]
    missing: list[str] = []
    why_not = ""
    for attempt in range(LISTINGS):
        if attempt:
            time.sleep(0.5)            # a listing taken while Claude Code writes its cache can lack an entry
        got, _, unread = read_listing(env, s)
        if unread:
            return [], strip(unread, s)
        now = [p for p in got if p.get("installPath")]
        # a bare name that more than one installed copy carries could mean either, so the run names each and is refused
        for n in only:
            ids = sorted(str(p.get("id")) for p in now if "@" not in n and name(p) == n)
            if len(ids) > 1:
                return [], (f"--only {n} names {len(ids)} installed copies ({', '.join(ids)}) — name the one meant as "
                            f"<name>@<marketplace>, e.g. --only {ids[0]}")
        pick = [p for p in now if not only or p.get("id") in only or name(p) in only]
        missing = [n for n in only if not any(p.get("id") == n or name(p) == n for p in pick)]
        if not pick or missing:
            continue
        # each picked plugin brings the installed plugins it depends on, and theirs in turn
        todo, absent = list(pick), None
        while todo and absent is None:
            owner = todo.pop()
            home = str(owner.get("id", "")).partition("@")[2]
            for named in dependencies_of(Path(owner["installPath"])):
                dep, _, market = named.partition("@")
                if any(name(p) == dep for p in pick):
                    continue
                # measured: a session given plugins by folder takes any copy given beside a plugin as its dependency;
                # the copy from the plugin's own marketplace, where one is installed, is the one an install resolves
                found = next((p for p in now if p.get("id") == f"{dep}@{market or home}"), None) \
                    or next((p for p in now if name(p) == dep), None)
                if found is None:
                    absent = dep
                    break
                pick.append(found)
                todo.append(found)
        if absent is None:
            return [p["installPath"] for p in pick], None
        why_not = (f"a plugin given depends on {absent}, which is not installed in this seat — Claude Code would disable "
                   f"the plugin; install a marketplace that lists it")
    if why_not:
        return [], why_not
    return [], (f"not listed as installed in this seat, with its installed copy's path, after {LISTINGS} listings: "
                f"{', '.join(missing) if only else 'any plugin'} — run `install` first")


def users_own(server: dict) -> bool:
    """Whether a server a session's start lists is one of the user's own: its source the user's (`user`, `local`) where
    the start names one; else any server neither a given plugin's nor a connector."""
    source = server.get("source")
    if isinstance(source, str) and source:
        return source in ("user", "local")
    return not str(server.get("name", "")).startswith(("plugin:", "claude.ai "))


def in_force(cmd: list[str], option: str) -> str | None:
    """The value an option takes in a command as it is run — its last occurrence, as Claude Code reads it; None when
    the command does not carry it."""
    at = [i for i, a in enumerate(cmd[:-1]) if a == option]
    return cmd[at[-1] + 1] if at else None


def cmd_run(seat: str, prompt_file: str, out: str, only: list[str], plugin_dirs: list[str], no_plugin: bool,
            env_pairs: list[str], cwd: str | None, allowed: list[str], model: str | None, resume: str | None,
            settings: str | None, control: bool, extra: list[str], permission_mode: str = PERMISSION_MODE,
            project_servers: bool = False) -> int:
    s = seat_of(seat)
    if s is None:
        return refuse(f"not a seat made by `new` (no {MARKER} in it)", refused=seat)
    where = Path(cwd).resolve() if cwd else s
    if not inside(s, where):
        return refuse("--cwd must be the seat or a folder inside it", s, refused=str(where))
    if settings is not None and not (inside(s, Path(settings)) and Path(settings).resolve() != s):
        return refuse("--settings must be a file inside the seat", s, refused=settings)
    if control and project_servers:
        return refuse("--project-servers has no meaning under --control, which keeps every tool server", s)
    named: dict[str, str] = {}
    for pair in env_pairs:
        name, _, value = pair.partition("=")
        if not name or not value or name in KEEP_ENV or name in CONNECTORS_OFF:
            return refuse("--env takes NAME=PATH, a name other than the seven every seat keeps and the switch it sets "
                          f"itself ({', '.join(CONNECTORS_OFF)})", s, refused=pair)
        if not inside(s, Path(value)):
            return refuse("--env must name a place inside the seat", s, refused=pair)
        named[name] = str(Path(value).resolve())
    for d in plugin_dirs:
        if not (Path(d) / ".claude-plugin" / "plugin.json").is_file():
            return refuse("--plugin-dir must be a plugin's folder (it holds .claude-plugin/plugin.json)", s, refused=d)
    plugins: list[str] = [str(Path(d).resolve()) for d in plugin_dirs]
    if not no_plugin and (only or not plugin_dirs):
        found, why = installed_dirs(s, only)
        if why:
            return refuse(why, s)
        plugins += found
    # the caller's own options come first and the seat's after them: Claude Code takes an option's last occurrence, so
    # none of the caller's can undo a switch the seat sets — the transcript's format, its setting sources
    cmd = ["claude", "-p", Path(prompt_file).read_text(encoding="utf-8"), *extra, "--output-format", "stream-json",
           "--verbose"]
    if not control:
        # the user's settings out; the user's claude.ai connectors are kept out by the environment (CONNECTORS_OFF),
        # since `--strict-mcp-config` would keep the given plugins' own tool servers out with them
        cmd += ["--setting-sources", "project,local"]
    for p in plugins:
        cmd += ["--plugin-dir", p]
    # a headless session has no one to answer a permission prompt, so it runs in auto mode by default
    cmd += ["--permission-mode", permission_mode]
    if allowed:
        cmd += ["--allowedTools", *allowed]
    if model:
        cmd += ["--model", model]
    if resume:
        cmd += ["--resume", resume]
    # a headless session starts the servers its starting folder's `.mcp.json` declares, unasked: no plugin under test,
    # so they are kept out unless the caller admits them — by a settings file the seat writes inside itself, the
    # caller's settings carried into it; `disabledMcpjsonServers` keeps them out, `enableAllProjectMcpServers` approves
    declared = [] if control else declared_servers(where, s)
    caller_settings = str(Path(settings).resolve()) if settings else None
    dropped: list[str] = []
    # a caller's settings are read whatever the folder declares, under --control too: a file the seat may carry into
    # its own, or passes to the session as it stands, is one it has read
    mine = read_settings(settings)
    if mine is None:
        return refuse("--settings must hold a JSON object, to be carried into the settings file the seat writes for "
                      "the folder's own tool servers or passed to the session", s, refused=settings)
    named_out = mine.get("disabledMcpjsonServers", [])
    if not isinstance(named_out, list) or not all(isinstance(n, str) for n in named_out):
        return refuse("--settings' disabledMcpjsonServers must be a list of server names, to be joined with the "
                      "servers the seat keeps out", s, refused=settings)
    if declared:
        if project_servers:
            written_settings = {**mine, "enableAllProjectMcpServers": True}
        else:
            # keeping them out, the seat leaves out a caller's key that would let them in: only the disabling was measured
            dropped = [k for k in ("enableAllProjectMcpServers", "enabledMcpjsonServers") if k in mine]
            written_settings = {**{k: v for k, v in mine.items() if k not in dropped},
                                "disabledMcpjsonServers": sorted(set(named_out) | set(declared))}
        folder = s / ".seat-settings"
        folder.mkdir(exist_ok=True)
        written = folder / f"{uuid.uuid4().hex[:12]}.json"
        written.write_text(json.dumps(written_settings, indent=2))
        settings = str(written)
    if settings:
        cmd += ["--settings", str(Path(settings).resolve())]
    env = seat_env(**named, **({} if control else CONNECTORS_OFF))
    sidecar = Path(out).with_suffix(Path(out).suffix + ".env.json") if Path(out).suffix != ".jsonl" \
        else Path(out).with_suffix(".env.json")
    sidecar.write_text(strip(json.dumps(
        {"env_keys": sorted(env), "named": named, "control": control,
         "setting_sources": in_force(cmd, "--setting-sources"), "claudeai_connectors": "on" if control else "off",
         "user_settings_source": "on" if "user" in (in_force(cmd, "--setting-sources") or "user").split(",") else "off",
         "plugin_dirs": plugins, "cwd": str(where), "permission_mode": permission_mode, "allowed_tools": allowed,
         "model": model, "resume": resume,
         "settings": str(Path(settings).resolve()) if settings else None, "caller_settings": caller_settings,
         "project_servers": {"declared": declared, "admitted": bool(declared) and project_servers,
                             "caller_keys_left_out": dropped},
         "passed_through": extra, "stdin": "closed",
         "started_at": datetime.now(timezone.utc).isoformat()}, indent=2), s))
    with open(out, "w") as sink:
        code = subprocess.run(cmd, cwd=where, env=env, stdin=subprocess.DEVNULL, stdout=sink,
                              stderr=subprocess.STDOUT).returncode
    # what the session got, read from its own start: the tool servers it listed, or that its start was never seen
    init = next((e for e in events(Path(out)) if e.get("type") == "system" and e.get("subtype") == "init"), None)
    side = json.loads(sidecar.read_text())
    started = None if init is None else [str(m.get("name", "")) for m in init.get("mcp_servers", []) or []
                                         if isinstance(m, dict)]
    side["servers_at_start"] = started
    # what was seen, apart from the switch: a start lists each server with its source (`user`, `local`, `project`,
    # `claudeai`), measured, and only the user's own settings' servers are the user's own (`users_own`)
    side["user_tool_servers"] = None if init is None else (
        "on" if any(users_own(m) for m in init.get("mcp_servers", []) or [] if isinstance(m, dict)) else "off")
    # the plugins the session's start disabled, with Claude Code's reason: a given plugin disabled is a failed run
    errors = [e for e in (init or {}).get("plugin_errors") or [] if isinstance(e, dict)]
    given = {read_object(Path(p) / ".claude-plugin" / "plugin.json").get("name") for p in plugins} - {None}
    disabled = [e for e in errors if str(e.get("plugin", "")).split("@")[0] in given and e.get("type") in DISABLING]
    side["plugin_errors"] = errors
    sidecar.write_text(strip(json.dumps(side, indent=2), s))
    if disabled:
        return say({"ok": False, "exit": code, "transcript": str(Path(out).resolve()), "beside_it": str(sidecar),
                    "why": "the session's start disabled a plugin it was given: " + "; ".join(
                        f"{e.get('plugin')}: {e.get('message') or e.get('type')}" for e in disabled)}, s, 1)
    return say({"ok": code == 0, "exit": code, "transcript": str(Path(out).resolve()), "beside_it": str(sidecar)},
               s, code)


# ── the transcript reader, shared by every grader ───────────────────────────────────────────────────────────────────
def parsed(text: str) -> list[dict]:
    """Every JSON object among a stream-json text's lines, in order; a line that is not one is left out."""
    out = []
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def events(path: Path) -> list[dict]:
    """Every JSON event of a stream-json transcript, in order; a line that is not JSON is left out."""
    return parsed(Path(path).read_text(encoding="utf-8", errors="replace"))


def _content(e: dict) -> list:
    """An event's message content, or an empty list: some events carry `message` as a string, or carry none."""
    msg = e.get("message")
    content = msg.get("content", []) if isinstance(msg, dict) else []
    return content if isinstance(content, list) else []


def tool_calls(evs: list[dict]) -> list[dict]:
    """Every tool call in order, each with the text of its result, whether that result was an error, whether it was
    answered, and when it was asked and answered."""
    calls, by_id = [], {}
    for e in evs:
        content = _content(e)
        if e.get("type") == "assistant":
            for c in content if isinstance(content, list) else []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    call = {"name": c.get("name"), "input": c.get("input") or {}, "result": "", "error": False,
                            "answered": False, "asked_at": e.get("timestamp"), "answered_at": None}
                    calls.append(call)
                    by_id[c.get("id")] = call
        elif e.get("type") == "user":
            for c in content if isinstance(content, list) else []:
                if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("tool_use_id") in by_id:
                    body = c.get("content")
                    if isinstance(body, list):
                        body = " ".join(x.get("text", "") for x in body if isinstance(x, dict))
                    by_id[c["tool_use_id"]].update(result=str(body), error=bool(c.get("is_error")), answered=True,
                                                   answered_at=e.get("timestamp"))
    return calls


def seconds(start: str | None, end: str | None) -> float | None:
    """The seconds between two of the transcript's timestamps."""
    try:
        return round((datetime.fromisoformat(end.replace("Z", "+00:00"))
                      - datetime.fromisoformat(start.replace("Z", "+00:00"))).total_seconds(), 1)
    except (AttributeError, TypeError, ValueError):
        return None


def tool_references(evs: list[dict]) -> list[str]:
    """Every tool a tool search offered the session — the `tool_reference` blocks of its results."""
    out = []
    for e in evs:
        content = _content(e) if e.get("type") == "user" else []
        for c in content if isinstance(content, list) else []:
            if isinstance(c, dict) and c.get("type") == "tool_result" and isinstance(c.get("content"), list):
                out += [x.get("tool_name", "") for x in c["content"]
                        if isinstance(x, dict) and x.get("type") == "tool_reference"]
    return out


# ── the command line ────────────────────────────────────────────────────────────────────────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="the clean seat, for any Claude Code plugin")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("root")
    c = sub.add_parser("check")
    c.add_argument("seat")
    i = sub.add_parser("install")
    i.add_argument("seat")
    i.add_argument("--marketplace", required=True, help="a folder holding .claude-plugin/marketplace.json, or a "
                                                       "repository Claude Code can add as a marketplace")
    r = sub.add_parser("run")
    r.add_argument("seat")
    r.add_argument("--prompt-file", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--only", nargs="+", action="extend", default=[],
                   help="the installed plugins to give, each with the plugins it depends on (default: every one); "
                        "every name of every --only is kept; a bare name two installed copies carry is refused, "
                        "and name@marketplace picks one")
    r.add_argument("--project-servers", action="store_true",
                   help="admit the tool servers the starting folder's own .mcp.json declares, which a run keeps out "
                        "otherwise; the user's stay out")
    r.add_argument("--plugin-dir", action="append", default=[], help="a plugin folder given as it stands, uninstalled")
    r.add_argument("--no-plugin", action="store_true", help="give no plugin at all")
    r.add_argument("--env", action="append", default=[], help="NAME=PATH, a variable naming a place inside the seat")
    r.add_argument("--cwd", help="start the session here instead of the seat (inside it)")
    r.add_argument("--allowed-tools", nargs="*", default=[])
    r.add_argument("--model")
    r.add_argument("--permission-mode", default=PERMISSION_MODE,
                   help=f"the session's permission mode (default: {PERMISSION_MODE})")
    r.add_argument("--resume", help="continue the session this id names, the prompt its next turn")
    r.add_argument("--settings", help="a settings file of the test's own, inside the seat")
    r.add_argument("--control", action="store_true", help="keep the user's settings and tool servers (the probe's "
                                                          "other way)")
    rm = sub.add_parser("remove")
    rm.add_argument("root")
    rm.add_argument("seat")
    a, extra = ap.parse_known_args(argv)
    if extra and a.cmd not in ("check", "run"):
        ap.error(f"unrecognized arguments: {' '.join(extra)}")
    if a.cmd == "new":
        return cmd_new(a.root)
    if a.cmd == "check":
        return cmd_check(a.seat, extra)
    if a.cmd == "install":
        return cmd_install(a.seat, a.marketplace)
    if a.cmd == "run":
        return cmd_run(a.seat, a.prompt_file, a.out, a.only, a.plugin_dir, a.no_plugin, a.env, a.cwd,
                       a.allowed_tools, a.model, a.resume, a.settings, a.control, extra, a.permission_mode,
                       a.project_servers)
    return cmd_remove(a.root, a.seat)


if __name__ == "__main__":
    sys.exit(main())
