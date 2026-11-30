# subagents — a separate context window for one piece of work

## What it is

A subagent is a second agent the main session hands a task to. It works in its own context window, with its own
system prompt and its own set of tools, and returns only its final answer. The searching, reading and logs it needed
never enter the main conversation.

A custom subagent is a Markdown file: YAML frontmatter, then the body, which is its system prompt.

```markdown
---
name: code-reviewer
description: Reviews code for quality and security. Use after any change to source files.
tools: Read, Glob, Grep
model: sonnet
---

You are a code reviewer. When invoked, read the changed files and report specific,
actionable findings on quality, security and conventions.
```

It gives isolation and specialization. It gives no shared state between subagents. A subagent returns its result to
the session that started it; subagents that session gave names to when it started them can also message each other.
A subagent does not inherit the skills of the conversation that started it.

## Its types

**Built-in.** `Explore` is read-only and made for finding files and searching code. `Plan` is the research agent of
plan mode. `general-purpose` has every tool, for multi-step tasks. `Plan` and `general-purpose` inherit the session's
model.

**Custom, by place.** Where two share a name, the higher place wins.

| place | reach | priority |
|---|---|---|
| managed settings | the organization | 1 |
| the `--agents` flag (JSON) | one session | 2 |
| `.claude/agents/<name>.md` | one project | 3 |
| `~/.claude/agents/<name>.md` | every project of the user | 4 |
| a plugin's `agents/` folder | wherever the plugin is enabled | 5 |

**The frontmatter fields.** `name` and `description` are required; the rest are optional.

| field | what it sets |
|---|---|
| `name` | its identifier: lowercase letters and hyphens |
| `description` | when the main session should hand work to it; delegation is decided by this |
| `tools` · `disallowedTools` | the tools it has (all, when omitted) and the tools removed |
| `model` | `sonnet`, `opus`, `haiku`, a full model ID, or `inherit` (the default) |
| `permissionMode` | `default` · `acceptEdits` · `auto` · `dontAsk` · `bypassPermissions` · `plan` |
| `maxTurns` | the most turns it may take |
| `skills` | skills whose full text is loaded into it at start |
| `mcpServers` | tool servers it has: defined inline (connected only while it runs) or named (sharing the session's connection) |
| `hooks` | hooks that exist only while it runs |
| `memory` | a folder it keeps between runs: `user`, `project` or `local` |
| `background` | always run as a background task |
| `effort` | its effort level |
| `isolation` | `worktree`: it works in its own git worktree, removed when it changes nothing |
| `color` | its display color |
| `initialPrompt` | a first turn submitted when it runs as the main session's agent |

A plugin's subagent ignores `permissionMode`, `mcpServers` and `hooks`.

**Memory scopes.** `user` keeps `~/.claude/agent-memory/<name>/`; `project` keeps `.claude/agent-memory/<name>/`,
shareable through version control; `local` keeps `.claude/agent-memory-local/<name>/`, which stays out of it. With
memory on, the subagent's prompt includes the first 200 lines or 25KB of its `MEMORY.md`, and it gains Read, Write and
Edit to maintain the folder.

**Nesting.** A subagent can start subagents, to a depth of three by default.

**Loading.** Agent files are watched: a new or changed file is picked up within seconds, with no restart.

## The ecosystem patterns

- **Keeping the main context clean.** A side task that would flood the conversation with search results or logs it
  will not need again is handed to a subagent.
- **A subagent scoring another's output.** One agent makes a thing; a scoring subagent, which only scores, returns a
  number and its reasons; below the threshold the maker revises, at or above it the work moves on. With a stated schema and
  threshold the judgment stops being opinion and becomes a gate. See `patterns`.
- **Scorers in a chain.** A scored, approved output becomes the input of the next maker and its scorer, with a person
  looking only where a threshold says to.
- **A worker with a proven procedure.** A task complex enough to hand to a subagent is complex enough to need written
  steps: a subagent left to improvise drifts as any agent does. The steps are worked out and tried in the main session
  first, kept as a skill, and given to the subagent to follow, with a folder of its own to work in. The same steps
  given to several subagents with different inputs is delegation that repeats.
- **A worker that starts knowing.** `skills:` gives a subagent its domain knowledge at start; `mcpServers:` gives it
  tools the main session does not carry; `memory:` lets it learn across runs.
- **Subagent or team.** Subagents live inside one session and report back to it. When workers must run for long,
  share findings, challenge each other and work from a shared task list, that is a team. A teammate can be started
  from a subagent definition, and while teams are turned on, a subagent the session starts with a name launches as a
  teammate.
- **Subagent or skill.** A skill adds to the current context; a subagent takes work out of it. A skill with
  `context: fork` runs as a subagent's task.

## Its sources

- https://code.claude.com/docs/en/sub-agents

## Below it

Nothing is beneath this node.
