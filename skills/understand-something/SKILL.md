---
name: understand-something
description: Returns what a thing is — its definition, its types and the patterns it is used in — for every Claude Code part (the instruction file, skills, hooks, tool servers, slash commands, subagents, plugins, teams), for the systems built from those parts, and for how understandings and compile methods are themselves written. Use before making, changing or choosing between Claude Code parts, and whenever asked what one is or how it works. Pass the name of the thing.
argument-hint: "[thing]"
---

# understand-something

The thing asked about: **$ARGUMENTS**

These are the canonical understandings of `paia-base-kit`, listed here. An understanding describes a thing: what it is,
its types, the patterns it is used in, its sources. It holds no steps. The steps to make a thing are returned by the
skill `compile-something`.

## The user's own understandings

The person who installed this plugin cannot add to the tree listed here. Their own understandings are kept in a skill of
their own, the first of a pair: `<their name>s-understand-something` (for a user named Ada, `adas-understand-something`),
kept wherever their Claude Code keeps their skills. It is shaped like this one: a `SKILL.md` that lists its first level,
and node folders each holding a `node.md`.

A thing not found here is looked for there. Look through the skills this session lists for one whose name ends in
`s-understand-something`, and open it with the thing's name. When there is no such skill, or it does not hold the
thing, say that neither tree holds it; the method that adds it is `compile-something understanding`.

## How to open an understanding

The understandings are a tree of plain files in this skill's folder, `${CLAUDE_SKILL_DIR}`. A node is a folder holding
one file, `node.md`, and the folders of the nodes beneath it.

1. Take the thing named above. If nothing is named, show the first level below and ask which thing is wanted.
2. If the name is a path (`claude-code/hooks`), open `${CLAUDE_SKILL_DIR}/claude-code/hooks/node.md` with the Read tool.
3. Otherwise find it one level at a time. Pick the first-level node it belongs under and open that node's file,
   `${CLAUDE_SKILL_DIR}/<node>/node.md`. Its last section, `Below it`, lists the nodes beneath it, one line each; open
   the one that names the thing, `${CLAUDE_SKILL_DIR}/<node>/<child>/node.md`, and go on down the same way.
4. Read the node whole. Open a node beneath it only when the question needs it.

## The first level

- `claude-code` — Claude Code seen three ways, and beneath it each of its eight parts (the instruction file, skills, hooks, tool servers, slash commands, subagents, plugins, teams) and the patterns made of those parts alone (`claude-code/patterns`, which is where a system of several parts is described)
- `understanding-system` — how an understanding is written, kept and found
- `compilation-system` — how a compile method is written, kept and found
