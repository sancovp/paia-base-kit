# claude-code — make a Claude Code part, or a system of them

## First

Open the understanding `claude-code` with the skill `understand-something`, and read it whole: the table of what each
part gives, and the three ways of seeing Claude Code.

## What to decide

- **Is the goal one part or several?** One part: its method is beneath this node. Several parts working together:
  `compile-something claude-code/system`, begun at its own `First`.
- **Which part.** Use the table of what each part gives in the understanding. If two parts seem to fit, or the goal
  needs more than one, it is a system: `compile-something claude-code/system`, begun at its own `First`, decides part by part.

## The steps

1. Name the thing to make in one sentence: what it must do, for whom, and what must be true when it works.
2. Pick the part from that sentence, as decided above.
3. Open that part's method, `compile-something claude-code/<the part>`, and begin it at its own `First`.

## The check

1. The method you opened is listed in `Below it` and makes the part named in step 2: its first line says so.
2. Its `First` names the understanding of that same part. If it names another, you opened the wrong method.

The made part is checked by that method's own `The check`.

## Its aids

Each part's method names its own.

## Below it

- `instruction-file` — write or repair a `CLAUDE.md` and its rule files
- `skill` — make a skill: its folder, its `SKILL.md`, its files
- `hook` — make a hook: its script, its declaration, its test
- `tool-server` — build an MCP server and connect it, or connect an existing one
- `slash-command` — make a command a person types
- `subagent` — make a subagent definition
- `plugin` — package parts as a plugin with its marketplace file
- `team` — set up and run an agent team
- `system` — map a goal onto the parts it needs, make each, then test and package the whole
