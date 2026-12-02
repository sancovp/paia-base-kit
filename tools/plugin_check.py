#!/usr/bin/env python3
"""plugin_check.py — the release check of a Claude Code plugin's folder, run before a version of it is released.

    python3 plugin_check.py PLUGIN --ledger LEDGER [--record] [--no-validate]

PLUGIN is the folder holding `.claude-plugin/plugin.json`. LEDGER is a JSON file the plugin's own project keeps beside
it, naming each released version's payload digest; `--record` writes the current version's digest into it once every
check passes. Each finding is printed with the file it is about and the fix; exit 1 on any finding, 0 when there is
none. Standard library only; `claude` on the path for `claude plugin validate --strict` unless `--no-validate`.

The checks:
  - the manifest's version and its marketplace entry's version are equal (`.claude-plugin/marketplace.json`, the entry
    naming the plugin), when the folder carries a marketplace file
  - a payload changed at a version the ledger already records is refused: the payload is every file the folder holds
    but its two manifests, digested by path, bytes and executable bit, so any change to it raises the version
  - no `CLAUDE.md` at the plugin's root: a plugin install loads none, and an agent a plugin delivers ships inside its
    install skill
  - no machine path in any file: a home folder named by a user's name under the two folders that hold homes or under
    the home's tilde, or a temporary folder of the system (the patterns are `MACHINE_PATH`, built from its parts)
  - `claude plugin validate --strict` passes on the plugin, its manifest and its skills folder
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

MANIFESTS = (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json")
SKIP_DIRS = ("__pycache__", ".git")
SKIP_FILES = (".DS_Store",)
# built from its parts, so this file's own text holds none of the paths it refuses
_S = "/"
MACHINE_PATH = re.compile("|".join([
    _S + "Users" + _S + "[A-Za-z]", _S + "home" + _S + "[A-Za-z]",            # a home folder named by its user
    _S + "private" + _S + "(?:tmp|var)" + _S, _S + "var" + _S + "folders" + _S,  # the system's temporary folders
    r"(?<![\w.])" + _S + "tmp" + _S, r"(?<![\w/])~" + _S + "[A-Za-z_]",
]))


def payload_files(plugin: Path) -> list[Path]:
    out = []
    for dp, dns, fns in os.walk(plugin):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            p = Path(dp) / fn
            if fn not in SKIP_FILES and p.relative_to(plugin).as_posix() not in MANIFESTS:
                out.append(p)
    return out


def payload_digest(plugin: Path) -> str:
    """One digest over every payload file: its path, its executable bit and its bytes."""
    h = hashlib.sha256()
    for p in payload_files(plugin):
        h.update(p.relative_to(plugin).as_posix().encode() + b"\0")
        h.update(b"x" if os.access(p, os.X_OK) else b"-")
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def read_object(path: Path) -> dict | None:
    """A JSON file's object; None when it is not JSON or holds no object, which the check reports as a finding."""
    try:
        got = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None
    return got if isinstance(got, dict) else None


def finding(where: str, what: str, fix: str) -> dict:
    return {"file": where, "finding": what, "fix": fix}


def check(plugin: Path, ledger: Path, validate: bool = True) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    manifest_path = plugin / ".claude-plugin" / "plugin.json"
    if not manifest_path.is_file():
        return [finding(str(manifest_path), "no plugin manifest", "give the plugin a .claude-plugin/plugin.json")], {}
    manifest = read_object(manifest_path)
    if manifest is None:
        return [finding(".claude-plugin/plugin.json", "the manifest is not a JSON object",
                        "write plugin.json as one JSON object")], {}
    name, version = manifest.get("name"), manifest.get("version")
    if not version:
        findings.append(finding(".claude-plugin/plugin.json", "the manifest states no version",
                                "write a version into plugin.json"))
    market_path = plugin / ".claude-plugin" / "marketplace.json"
    if market_path.is_file():
        market = read_object(market_path)
        plugins = market.get("plugins") if market is not None else None
        entry = next((p for p in plugins if isinstance(p, dict) and p.get("name") == name), None) \
            if isinstance(plugins, list) else None
        if market is None or not isinstance(plugins, list):
            findings.append(finding(".claude-plugin/marketplace.json", "the marketplace file is not a JSON object "
                                    "with a list of plugins", "write marketplace.json as one object whose `plugins` "
                                    "is a list"))
        elif entry is None:
            findings.append(finding(".claude-plugin/marketplace.json", f"no marketplace entry names {name}",
                                    "add the plugin's entry to its marketplace file"))
        elif entry.get("version") != version:
            findings.append(finding(".claude-plugin/marketplace.json",
                                    f"the marketplace entry's version {entry.get('version')} is not the manifest's "
                                    f"{version}", "write the one version into both manifests"))
    digest = payload_digest(plugin)
    recorded = read_object(ledger) if ledger.is_file() else {}
    if recorded is None:
        findings.append(finding(str(ledger.name), "the ledger is not a JSON object of versions to digests",
                                "restore the ledger from git, or give it as {} for a plugin with no release yet"))
        recorded = {}
    if version in recorded and recorded[version] != digest:
        findings.append(finding(str(ledger.name), f"the payload changed at version {version}, which the ledger "
                                                  f"already records with another digest",
                                "raise the version in plugin.json and in the marketplace entry"))
    if (plugin / "CLAUDE.md").exists():
        findings.append(finding("CLAUDE.md", "a CLAUDE.md at the plugin's root, which a plugin install never loads",
                                "remove it; an agent the plugin delivers ships inside its install skill"))
    for p in payload_files(plugin) + [manifest_path] + ([market_path] if market_path.is_file() else []):
        try:
            lines = p.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(lines, 1):
            m = MACHINE_PATH.search(line)
            if m:
                findings.append(finding(f"{p.relative_to(plugin).as_posix()}:{n}",
                                        f"a machine path ({m.group(0)}…)",
                                        "name a place by a role, a variable or a path relative to the plugin"))
    if validate:
        targets = [plugin, manifest_path] + ([plugin / "skills"] if (plugin / "skills").is_dir() else [])
        for t in targets:
            try:
                r = subprocess.run(["claude", "plugin", "validate", "--strict", str(t)], capture_output=True,
                                   text=True, stdin=subprocess.DEVNULL)
            except OSError as e:
                findings.append(finding(t.relative_to(plugin).as_posix() if t != plugin else ".",
                                        f"claude plugin validate --strict could not be run ({type(e).__name__}: {e})",
                                        "put Claude Code's `claude` on the path, or pass --no-validate and run the "
                                        "validator where it is"))
                break
            if r.returncode != 0:
                tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
                findings.append(finding(t.relative_to(plugin).as_posix() if t != plugin else ".",
                                        "claude plugin validate --strict failed: " + " | ".join(tail),
                                        "fix what the validator names"))
    return findings, {"name": name, "version": version, "digest": digest}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="the release check of a Claude Code plugin's folder")
    ap.add_argument("plugin")
    ap.add_argument("--ledger", required=True, help="the plugin's ledger of each released version's payload digest")
    ap.add_argument("--record", action="store_true", help="write the current version's digest once every check passes")
    ap.add_argument("--no-validate", action="store_true", help="leave out claude plugin validate --strict")
    a = ap.parse_args(argv)
    plugin, ledger = Path(a.plugin).resolve(), Path(a.ledger)
    findings, state = check(plugin, ledger, not a.no_validate)
    for f in findings:
        print(f"FINDING  {f['file']} — {f['finding']} — fix: {f['fix']}")
    if findings:
        print(f"REFUSED  {len(findings)} finding(s)")
        return 1
    if a.record:
        recorded = (read_object(ledger) or {}) if ledger.is_file() else {}
        recorded[state["version"]] = state["digest"]
        ledger.write_text(json.dumps(dict(sorted(recorded.items())), indent=2) + "\n", encoding="utf-8")
    print(f"PASSED  {state['name']} {state['version']} — payload {state['digest'][:12]}"
          + (" — recorded" if a.record else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
