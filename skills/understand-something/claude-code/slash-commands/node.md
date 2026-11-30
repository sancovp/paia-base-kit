# slash-commands — entries a person types

## What it is

A slash command is a name a person types after `/` to make something happen in a session: `/help`, `/mcp`, `/review`.
It is the person's entry point. A command a person adds is a Markdown file whose text is put to the model when the
command is typed, with whatever was typed after the name available as arguments.

It gives a trigger a person controls. It gives no workflow control (it fires once), no state, and nothing the model
starts by itself unless it is also a skill.

## Its types

**Built-in commands** are part of Claude Code and act on the session itself: `/help`, `/clear`, `/compact`, `/memory`,
`/hooks`, `/mcp`, `/agents`, `/plugin`, `/init`.

**Custom commands are one thing with skills.** There are two ways to make `/name`, and both make the same thing:

| form | path | what it is |
|---|---|---|
| a skill | `.claude/skills/<name>/SKILL.md` (or the personal or plugin place) | a folder, able to carry other files; the current form |
| a command file | `.claude/commands/<name>.md` | one flat Markdown file; the older form, still read |

A command file takes the same frontmatter as a skill except `name` and `paths` (the name is the file's name), and the
same substitutions: `$ARGUMENTS`, `$1`, `` !`command` ``. Where a skill and a command file share a name, the skill wins.

**By who may call it.** A skill with `disable-model-invocation: true` is a command in the strict sense: only a person
can start it. Without that field the model may start it too.

**Commands from other parts.** A plugin's skills and commands are namespaced, `/plugin-name:name`. A tool server's
prompts appear as `/mcp__<server>__<prompt>`.

## The ecosystem patterns

- **The thinnest layer.** A command is an entry point, not a system. The good ones are brief: they start something and
  hand off to what does the work: a skill's instructions, a tool server's procedure, a subagent.
- **A command for what must not start by itself.** Anything with side effects a person wants to time (a deploy, a
  commit, a release) is a skill with `disable-model-invocation: true`, so it exists only as a command.
- **Command or another part.** An action the agent should start is a skill or a hook. A reaction to an event is a
  hook. Knowledge is a skill. A capability is a tool server. A command is for the moment a person decides.
- **Pre-approved tools.** `allowed-tools` in the frontmatter lets the command's own steps run without a permission
  prompt each time, which is what makes a one-word command feel like one action.

## Its sources

- https://code.claude.com/docs/en/skills — custom commands are documented with skills
- https://code.claude.com/docs/en/commands — the built-in commands

## Below it

Nothing is beneath this node.
