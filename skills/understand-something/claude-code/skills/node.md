# skills — a folder with a `SKILL.md`

## What it is

A skill is a folder holding a file named `SKILL.md`: YAML frontmatter between `---` lines, then Markdown instructions.
Claude Code lists every skill's name and description in the session; the body is loaded only when the skill is used,
either because the model judged the description to fit the task or because a person typed `/skill-name`. A skill may
carry other files beside `SKILL.md` (reference pages, templates, scripts), read or run only when the body says so.

It gives reusable instructions at almost no standing cost. It gives no enforcement (the model may not follow it), no
state between uses, and no guarantee it will be chosen: the description decides that.

```
my-skill/
├── SKILL.md       the instructions (required)
├── reference.md   detail read when needed
└── scripts/       programs the instructions run
```

## Its types

**By place.** A skill's place decides who has it.

| place | path | who has it |
|---|---|---|
| enterprise | managed settings | everyone in the organization |
| personal | `~/.claude/skills/<name>/SKILL.md` | that user, in every project |
| project | `.claude/skills/<name>/SKILL.md` | everyone in the project |
| plugin | `<plugin>/skills/<name>/SKILL.md` | wherever the plugin is enabled |

Where two share a name, enterprise wins over personal and personal over project. A plugin's skill is named
`plugin-name:skill-name`, so it collides with none. Skills are also found in a `.claude/skills/` folder nested under
the working folder when Claude works with files there, and in the `.claude/skills/` of a folder added with `--add-dir`.

**By who may call it.**

| frontmatter | a person can call it | the model can call it | what sits in context |
|---|---|---|---|
| (default) | yes | yes | the description always; the body when used |
| `disable-model-invocation: true` | yes | no | nothing until a person calls it |
| `user-invocable: false` | no | yes | the description always; the body when used |

**By where it runs.** By default a skill's body joins the current conversation. With `context: fork` it runs in a
separate subagent, the body becoming that subagent's task, and `agent:` naming which subagent type.

**The frontmatter fields.** All are optional; `description` is the one that matters most.

| field | what it sets |
|---|---|
| `name` | the skill's name; defaults to the folder's name; lowercase letters, digits and hyphens, 64 characters at most |
| `description` | what the skill does and when to use it; the model chooses by this |
| `when_to_use` | more trigger phrases, appended to the description |
| `argument-hint` | the hint shown in autocomplete, such as `[issue-number]` |
| `arguments` | names for positional arguments, used as `$name` |
| `disable-model-invocation` · `user-invocable` | who may call it (above) |
| `allowed-tools` · `disallowed-tools` | tools usable without asking while the skill is active, and tools denied |
| `model` · `effort` | the model and effort while the skill is active |
| `context` · `agent` | `fork` to run in a subagent, and which type |
| `background` | run as a background task |
| `hooks` | hooks that exist only while the skill is active |
| `paths` | glob patterns limiting when the skill is offered |
| `shell` | `bash` or `powershell` for the shell lines below |
| `metadata` · `license` · `compatibility` | descriptive fields |

**Substitutions in the body.** `$ARGUMENTS` is everything passed (appended to the body when the body does not use it);
`$ARGUMENTS[N]` and `$N` are one argument by position from 0; `$name` is a named argument; `${CLAUDE_SKILL_DIR}` is the
skill's own folder; `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}` and `${CLAUDE_PROJECT_DIR}` are the session's; a plugin's
skill also has `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}`.

**Shell lines.** A `` !`command` `` in the body, or a fenced block opened with ```` ```! ````, is run before the body
reaches the model, and its output takes its place. The setting `disableSkillShellExecution` turns this off.

**Limits.** The description and `when_to_use` together are cut at 1,536 characters in the listing. A `SKILL.md` is
meant to stay under 500 lines, with longer material in files beside it.

**Reloading.** Claude Code watches the skill folders: an edit to a skill takes effect in the running session. A new
skill that does not appear is picked up by `/reload-skills`; a plugin's skills by `/reload-plugins`.

## The ecosystem patterns

- **Skill or instruction file.** A playbook pasted into chat again and again is a skill. Text every session needs is
  the instruction file.
- **Skill or hook.** A skill tells the model how; a hook makes sure. A skill that must hold a rule while it runs
  carries its own hook in `hooks:`, which exists only while the skill is active.
- **Skill or subagent.** A skill adds knowledge to the current context. A subagent takes work out of it. A skill with
  `context: fork` is both: the knowledge, run elsewhere. A subagent with a `skills:` field is the reverse: a worker
  that starts with the knowledge loaded.
- **A skill as a tree.** A skill whose `SKILL.md` only lists what is beneath it and says how to open one branch keeps
  any amount of material at the cost of one description.
- **Skill and slash command are one thing.** Every skill is also `/its-name` (see `slash-commands`).

## Its sources

- https://code.claude.com/docs/en/skills

## Below it

Nothing is beneath this node.
