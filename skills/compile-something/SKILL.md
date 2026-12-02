---
name: compile-something
description: Returns the exact steps to make a thing, fitted to the case at hand — an instruction file, a skill, a hook, a tool server, a slash command, a subagent, a plugin, a team, or a whole system built from those Claude Code parts — and the steps to write a new understanding or a new compile method; it also carries the two programs that check a plugin before it is released, a release check of its folder and a clean seat to install and try it in. Use when about to build, change, package, check or release any Claude Code part. Pass the name of the thing to make.
argument-hint: "[thing to make]"
---

# compile-something

The thing to make: **$ARGUMENTS**

These are the canonical compile methods of `paia-base-kit`, listed here. A compile method commands: it opens the
understanding of the thing first, names what to decide, then gives the steps, the check and its aids. What a thing is,
is returned by the skill `understand-something`; a method never restates it.

## The user's own compile methods

The person who installed this plugin cannot add to the tree listed here. Their own methods are kept in a skill of their own,
the second of a pair: `<their name>s-compile-something` (for a user named Ada, `adas-compile-something`), kept wherever
their Claude Code keeps their skills. It is shaped like this one: a `SKILL.md` that lists its first level, and node
folders each holding a `node.md`.

A thing not found here is looked for there. Look through the skills this session lists for one whose name ends in
`s-compile-something`, and open it with the thing's name. When there is no such skill, or it does not hold the thing,
say that neither tree holds a method for it; the method that adds one is `method`, in the first level below.

## How to follow a method

The methods are a tree of plain files in this skill's folder, `${CLAUDE_SKILL_DIR}`. A node is a folder holding one
file, `node.md`, and the folders of the nodes beneath it.

1. Take the thing named above. If nothing is named, show the first level below and ask which thing is to be made.
2. If the name is a path (`claude-code/hook`), open `${CLAUDE_SKILL_DIR}/claude-code/hook/node.md` with the Read tool.
3. Otherwise find it one level at a time. Pick the first-level node it belongs under and open that node's file,
   `${CLAUDE_SKILL_DIR}/<node>/node.md`. Its last section, `Below it`, lists the nodes beneath it, one line each; open
   the one that names the thing, `${CLAUDE_SKILL_DIR}/<node>/<child>/node.md`.
4. Do the method's section `First` before anything else: open the understanding it names, with the skill
   `understand-something`, and read it whole.
5. Then follow the method in its own order: decide what `What to decide` asks, do `The steps` one by one, and run
   `The check` before saying the thing is made.
6. When a method sends you to another method, open that one the same way and begin at its own `First`. Every method
   has an understanding of its own, and the one you read for the first method does not stand in for it.

## The programs

Two programs ship beside the two skills, for checking any plugin before it is released. Each needs `python3` and
nothing beyond its standard library, and each prints how it is run with `--help`. The method `claude-code/plugin` runs
them in its check, through these two lines:

- the clean seat — `python3 ${CLAUDE_SKILL_DIR}/../../tools/clean_seat.py` — makes a marked folder nothing of your
  machine reaches (`new`), checks that a session there loads a folder's own instructions (`check`), installs a
  plugin's marketplace there signed out and checks every plugin it lists (`install`), starts one headless session
  there with the installed copies as its only addition (`run`), and removes the folder (`remove`)
- the release check — `python3 ${CLAUDE_SKILL_DIR}/../../tools/plugin_check.py` — checks a plugin's folder before a
  version is released: its two versions equal, a changed payload carrying a new version against the plugin's ledger,
  no `CLAUDE.md` at its root, no machine path in any file, and `claude plugin validate --strict` passing

## The first level

- `claude-code` — the methods for Claude Code's parts: an instruction file, a skill, a hook, a tool server, a slash command, a subagent, a plugin, a team, and a whole system built from them
- `understanding` — write a new understanding into an understand tree, making the user's own pair if it is not there
- `method` — write a new compile method into a compile tree, making the user's own pair if it is not there
