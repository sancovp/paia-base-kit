#!/usr/bin/env python3
"""clean_seat.py — the clean seat, one program for every Claude Code plugin: where a base Claude is tested with a
plugin as its only addition and nothing of the developer's machine loaded.

A seat is a fresh `seat-*` folder under a ROOT, marked by the file `.clean-seat` that `new` writes in it, with no
`CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md` or `.claude/rules/` in any folder above it, since a session loads
each of those from every folder above where it starts. Whatever a test installs goes inside the seat, so removing the
seat removes it all. Standard library only; the command line below and the same functions to import.

    python3 clean_seat.py new ROOT
        make a seat under ROOT and print its path; refused when an instruction file sits in a folder above it
    python3 clean_seat.py check SEAT [--model M]
        the seat's positive control: a folder in the seat gets a CLAUDE.md and a rule, each carrying a word made for
        the check, and a session there is asked for both; exit 0 only when it prints both
    python3 clean_seat.py install SEAT --marketplace SOURCE
        signed out, into the seat's own empty configuration folder: add the marketplace (a folder or a repository),
        install every plugin it lists, check each; print a JSON report, exit 0 only when every check holds
    python3 clean_seat.py run SEAT --prompt-file F --out T [--only NAME …] [--plugin-dir DIR …] [--no-plugin]
                                   [--env NAME=PATH …] [--cwd DIR] [--allowed-tools TOOL …] [--model M]
                                   [--resume ID] [--settings FILE] [--control] [--permission-mode MODE]
        one headless session in the seat or a folder inside it: an environment of seven names and the caller's, each
        caller's naming a place inside the seat; stdin closed; the user's settings and every tool server not a
        plugin's out; auto mode unless --permission-mode names another, since a headless session has no one to answer
        a permission prompt; each installed copy given by --plugin-dir; a stream-json transcript to T, and beside it
        T.env.json naming the environment's keys, every option and the moment the session started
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
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

PERMISSION_MODE = "auto"          # every session a seat starts runs in auto mode unless the caller names another
PREFIX = "seat-"
MARKER = ".clean-seat"
KEEP_ENV = ("HOME", "USER", "LOGNAME", "PATH", "LANG", "TERM", "TMPDIR")
INSTRUCTIONS = ("CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", ".claude/rules")
LISTINGS = 3                     # a listing taken while Claude Code writes its cache can lack an entry


# ── the seat ────────────────────────────────────────────────────────────────────────────────────────────────────────
def loaded_from_above(folder: Path) -> list[str]:
    """What a session started in `folder` would load from the folders above it: their instruction files and rules."""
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
    """A folder in the seat is given a CLAUDE.md and a rule, each stating a word made for this check, and a session
    started there is asked for both. Exit 0 only when it prints both: some places load no folder's instructions at all,
    and every probe there would answer no whatever was installed."""
    s = seat_of(seat)
    if s is None:
        return refuse(f"not a seat made by `new` (no {MARKER} in it)", refused=seat)
    probe = Path(tempfile.mkdtemp(prefix="check-", dir=s))
    try:
        # the words are in the planted files only, never in the question: a session prints them only having loaded them
        a, b = uuid.uuid4().hex[:10], uuid.uuid4().hex[:10]
        (probe / ".claude" / "rules").mkdir(parents=True)
        (probe / "CLAUDE.md").write_text(f"# The seat's role word is {a}\n")
        (probe / ".claude" / "rules" / "check.md").write_text(f"# The seat's rule word is {b}\n")
        ask = ("Your loaded instructions may state a seat's role word and a seat's rule word. Answer with exactly two "
               "tokens and nothing else: the role word, then the rule word; write NONE for one your instructions "
               "do not state.")
        cmd = ["claude", "-p", ask, "--setting-sources", "project,local", "--strict-mcp-config",
               "--permission-mode", PERMISSION_MODE, *extra]
        try:
            r = subprocess.run(cmd, cwd=probe, env=seat_env(), stdin=subprocess.DEVNULL, capture_output=True,
                               text=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired) as e:
            return refuse(f"the check's session could not be run ({type(e).__name__}: {e}) — this says nothing about "
                          f"the seat", s)
        said = r.stdout.strip()
        ok = r.returncode == 0 and a in said and b in said
        why = None if ok else (
            "the check's session ended with an error — this says nothing about the seat" if r.returncode != 0 else
            "a session in this seat does not load a folder's own CLAUDE.md and rules — every probe here would answer "
            "no; make the seat elsewhere")
        return say({"ok": ok, "found": {"CLAUDE.md": a in said, "rule": b in said}, "answer": said[:200],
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
    """The plugins `claude plugin list --json` names in the seat's configuration; none when it cannot be run."""
    try:
        r = subprocess.run(["claude", "plugin", "list", "--json"], env=env, cwd=seat, capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
    except OSError:
        return []
    try:
        got = json.loads(r.stdout or "[]")
    except json.JSONDecodeError:
        return []
    return got if isinstance(got, list) else []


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
    market = json.loads((folder / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")) if folder else {}
    checks["marketplace read"] = bool(market.get("plugins"))
    plugins = []
    for item in market.get("plugins", []):
        pid = f"{item['name']}@{market['name']}"
        src = item.get("source")
        plugin_folder = (folder / src).resolve() if isinstance(src, str) else None
        steps.append(run_step(["claude", "plugin", "install", pid], env, s, s))
        checks[f"{item['name']}: installed"] = steps[-1]["exit"] == 0
        plugins.append((item, pid, plugin_folder))
    now: list[dict] = []
    for _ in range(LISTINGS):
        now = listed(env, s)
        if all(any(p.get("id") == pid and p.get("installPath") for p in now) for _, pid, _ in plugins):
            break
    steps.append({"command": "claude plugin list --json", "exit": 0, "output": strip(json.dumps(now), s)[-4000:]})
    report_plugins = []
    for item, pid, plugin_folder in plugins:
        n = item["name"]
        manifest = (plugin_folder / ".claude-plugin" / "plugin.json") if plugin_folder else None
        version = json.loads(manifest.read_text(encoding="utf-8")).get("version") if manifest and manifest.is_file() \
            else item.get("version")
        entry = next((p for p in now if p.get("id") == pid), {})
        cached = Path(entry["installPath"]) if entry.get("installPath") else None
        have = files_of(cached) if cached and cached.is_dir() else {}
        want = files_of(plugin_folder) if plugin_folder and plugin_folder.is_dir() else {}
        skills = shipped_skills(plugin_folder) if plugin_folder else []
        checks[f"{n}: listed enabled at its manifest's version"] = (entry.get("enabled") is True
                                                                  and entry.get("version") == version)
        checks[f"{n}: installed copy inside the seat"] = bool(cached) and s in cached.resolve().parents
        checks[f"{n}: installed copy holds every skill it ships"] = bool(have) and all(
            f"skills/{k}/SKILL.md" in have for k in skills)
        if is_folder:
            checks[f"{n}: installed copy equals its source folder by sha256"] = bool(have) and have == want
        report_plugins.append({"plugin": pid, "version": version, "installed_copy": str(cached) if cached else None,
                               "skills": skills, "files": {"source": len(want), "installed": len(have)},
                               "differing": sorted(r for r in set(want) | set(have)
                                                   if want.get(r) != have.get(r))[:40] if is_folder else [],
                               "listed": {k: entry.get(k) for k in ("id", "version", "enabled", "scope")}})
    others = [p for p in now if p.get("id") not in {pid for _, pid, _ in plugins}]
    checks["every plugin listed, a dependency among them, enabled"] = all(p.get("enabled") is True for p in now) \
        and bool(now)
    report = {"ok": all(checks.values()), "checks": checks, "plugins": report_plugins,
              "dependencies": [{k: p.get(k) for k in ("id", "version", "enabled", "scope")} for p in others],
              "steps": steps}
    return say(report, s, 0 if report["ok"] else 1)


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def installed_dirs(s: Path, only: list[str]) -> tuple[list[str], str | None]:
    """The installed copies a session is given, one `--plugin-dir` each: those `only` names (a plugin's name or its
    `name@marketplace` id), else every plugin installed in the seat — a dependency among them, since Claude Code refuses
    a plugin given by its folder whose dependency is not loaded beside it."""
    env = seat_env(CLAUDE_CONFIG_DIR=str(s / "config"))
    for _ in range(LISTINGS):
        now = [p for p in listed(env, s) if p.get("installPath")]
        pick = [p for p in now if not only or p.get("id") in only or str(p.get("id", "")).split("@")[0] in only]
        missing = [n for n in only if not any(p.get("id") == n or str(p.get("id", "")).split("@")[0] == n
                                              for p in pick)]
        if pick and not missing:
            return [p["installPath"] for p in pick], None
    return [], (f"not listed as installed in this seat, with its installed copy's path, after {LISTINGS} listings: "
                f"{', '.join(missing) if only else 'any plugin'} — run `install` first")


def cmd_run(seat: str, prompt_file: str, out: str, only: list[str], plugin_dirs: list[str], no_plugin: bool,
            env_pairs: list[str], cwd: str | None, allowed: list[str], model: str | None, resume: str | None,
            settings: str | None, control: bool, extra: list[str], permission_mode: str = PERMISSION_MODE) -> int:
    s = seat_of(seat)
    if s is None:
        return refuse(f"not a seat made by `new` (no {MARKER} in it)", refused=seat)
    where = Path(cwd).resolve() if cwd else s
    if not inside(s, where):
        return refuse("--cwd must be the seat or a folder inside it", s, refused=str(where))
    if settings is not None and not (inside(s, Path(settings)) and Path(settings).resolve() != s):
        return refuse("--settings must be a file inside the seat", s, refused=settings)
    named: dict[str, str] = {}
    for pair in env_pairs:
        name, _, value = pair.partition("=")
        if not name or not value or name in KEEP_ENV:
            return refuse("--env takes NAME=PATH, a name other than the seven every seat keeps", s, refused=pair)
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
    cmd = ["claude", "-p", Path(prompt_file).read_text(encoding="utf-8"), "--output-format", "stream-json",
           "--verbose"]
    if not control:
        # the user's settings out, and every tool server not a plugin's out: a connector of the user's login attaches
        # to any session on that login unless `--strict-mcp-config` keeps it out
        cmd += ["--setting-sources", "project,local", "--strict-mcp-config"]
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
    if settings:
        cmd += ["--settings", str(Path(settings).resolve())]
    cmd += extra
    env = seat_env(**named)
    sidecar = Path(out).with_suffix(Path(out).suffix + ".env.json") if Path(out).suffix != ".jsonl" \
        else Path(out).with_suffix(".env.json")
    sidecar.write_text(strip(json.dumps(
        {"env_keys": sorted(env), "named": named, "control": control,
         "setting_sources": None if control else "project,local", "strict_mcp_config": not control,
         "plugin_dirs": plugins, "cwd": str(where), "permission_mode": permission_mode, "allowed_tools": allowed,
         "model": model, "resume": resume,
         "settings": str(Path(settings).resolve()) if settings else None, "passed_through": extra, "stdin": "closed",
         "started_at": datetime.now(timezone.utc).isoformat()}, indent=2), s))
    with open(out, "w") as sink:
        code = subprocess.run(cmd, cwd=where, env=env, stdin=subprocess.DEVNULL, stdout=sink,
                              stderr=subprocess.STDOUT).returncode
    return say({"ok": code == 0, "exit": code, "transcript": str(Path(out).resolve()), "beside_it": str(sidecar)},
               s, code)


# ── the transcript reader, shared by every grader ───────────────────────────────────────────────────────────────────
def events(path: Path) -> list[dict]:
    """Every JSON event of a stream-json transcript, in order; a line that is not JSON is left out."""
    out = []
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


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
    r.add_argument("--only", nargs="*", default=[], help="the installed plugins to give (default: every one)")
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
                       a.allowed_tools, a.model, a.resume, a.settings, a.control, extra, a.permission_mode)
    return cmd_remove(a.root, a.seat)


if __name__ == "__main__":
    sys.exit(main())
