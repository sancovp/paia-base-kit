# claude-code — Claude Code seen three ways, and its eight parts

## What it is

Claude Code is an agent that runs in a terminal, an editor or a desktop app, reads and changes files, runs commands,
and is configured by files. Everything a person adds to it is one of eight parts: the instruction file, skills, hooks,
tool servers, slash commands, subagents, plugins and teams. Each part gives one kind of thing and withholds the rest,
so knowing a part means knowing both.

What each part gives:

| part | what it gives | its strength of control |
|---|---|---|
| the instruction file | text loaded into every session | suggestion: the text is read, nothing checks it was followed |
| skills | instructions loaded when a task calls for them | suggestion, loaded on demand |
| hooks | a program run when an event happens, able to block it | enforcement |
| tool servers | new tools, backed by a running program that can keep state | capability, and enforcement inside the server |
| slash commands | an entry a person types | a trigger, fired once |
| subagents | a separate context window for one piece of work | delegation |
| plugins | several parts shipped as one installable unit | packaging |
| teams | several sessions working at once and messaging each other | coordination |

## Its types

There are three ways of seeing Claude Code. Each is true, and each later one contains the earlier.

1. **Parts assembled.** An agent is its instruction file plus its skills, hooks, tool servers and the rest. The parts
   are configured and the agent uses them. This is how the official documentation presents it. Its limit: it is
   static. Each session is independent and nothing compounds.
2. **A system that changes itself.** The agent's own work is observed (hooks see every event), recorded as data
   (files, a tool server's state), and turned into new configuration: a repeated procedure becomes a skill, a repeated
   violation becomes a hook, a repeated judgment becomes a scoring subagent. The parts are the same eight; what changes
   is that the agent writes them, about itself, from what happened.
3. **A system that takes over more of the work.** Each pattern turned into a part moves one thing from what the person
   must do to what the system does: an observed procedure runs without prompting, a caught violation is blocked
   automatically, a scored quality is enforced without review. The person drives less and steers more.

The person's role changes across the three: configure everything; drive and observe; steer and approve.

## The ecosystem patterns

- **Suggest or enforce.** The instruction file and skills are read by the model and may be ignored; hooks and a tool
  server's own logic run as programs and cannot be. A rule that must hold is a hook; a rule that should usually hold is
  text. The node `patterns` names this pattern and the others made of the parts alone.
- **Load always or load on demand.** The instruction file costs context in every session. A skill costs one line of
  description until it is used. Long reference material belongs in skills.
- **Same context or separate context.** A skill runs in the conversation that called it. A subagent runs in its own
  window and returns only its result. A team member is a whole separate session.
- **One project or many.** Parts placed in a project's `.claude/` folder belong to that project; parts placed in the
  user's `~/.claude/` folder follow the user everywhere; a plugin carries parts to other people.

## Its sources

- https://code.claude.com/docs — the official documentation, one page per part
- https://code.claude.com/docs/en/cli-reference — the command line's flags

## Below it

- `instruction-file` — `CLAUDE.md` and the rules folder: text loaded into every session
- `skills` — a folder with a `SKILL.md`: instructions loaded when a task calls for them
- `hooks` — a program run on an event, able to block it
- `tool-servers` — MCP servers: tools backed by a running program
- `slash-commands` — entries a person types, now one thing with skills
- `subagents` — a separate context window for one piece of work
- `plugins` — parts shipped together as one installable unit
- `teams` — several sessions working at once, messaging each other
- `patterns` — the named patterns made of those parts alone
