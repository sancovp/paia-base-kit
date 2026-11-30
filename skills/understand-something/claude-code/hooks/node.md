# hooks — a program run on an event, able to block it

## What it is

A hook is a handler that Claude Code runs when a named event happens in a session: before a tool call, after one, when
a prompt is submitted, when the model is about to stop, and so on. The handler receives a description of the event as
JSON and answers with an exit code and, optionally, JSON of its own. For many events that answer can stop the thing
that was about to happen and tell the model why.

A hook is the first part that controls rather than suggests: it runs as a program, whatever the model intended. It
sees a tool call, never the call's effect: a hook on the `Edit` and `Write` tools is not run when a `Bash` command
writes the same file, so a rule about an outcome is held only by a hook on every tool that can produce it. It gives no
memory from one run to the next (each run is separate; state is kept in a file the hook reads and writes) and
no data flow between hooks other than such files.

A hook is declared in JSON, under `hooks` in a settings file:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "if": "Bash(rm *)", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/block-rm.sh" }
        ]
      }
    ]
  }
}
```

The shape is always: the event's name, an array of groups, each group a `matcher` and its `hooks` array of handlers.

## Its types

**By event.** Thirty-four events, in families:

| family | events |
|---|---|
| the session | `SessionStart` · `Setup` · `SessionEnd` |
| each turn | `UserPromptSubmit` · `UserPromptExpansion` · `Stop` · `StopFailure` · `MessageDisplay` · `Notification` |
| tool calls | `PreToolUse` · `PermissionRequest` · `PermissionDenied` · `PostToolUse` · `PostToolUseFailure` · `PostToolBatch` · `PreSkillShellCommand` · `Elicitation` · `ElicitationResult` |
| subagents, tasks, teams | `SubagentStart` · `SubagentStop` · `TaskCreated` · `TaskCompleted` · `TeammateIdle` |
| context and files | `InstructionsLoaded` · `ConfigChange` · `CwdChanged` · `DirectoryAdded` · `FileChanged` |
| compaction | `PreCompact` · `PostCompact` |
| the model | `PreModelSwitch` · `PostModelSwitch` |
| worktrees | `WorktreeCreate` · `WorktreeRemove` |

**By handler.** Five kinds, set by `type`:

| type | what runs | its own fields |
|---|---|---|
| `command` | a shell command; the event's JSON arrives on stdin | `command` · `args` · `async` · `asyncRewake` · `shell` · `onFailure` |
| `http` | an HTTP POST of the event's JSON | `url` · `headers` · `allowedEnvVars` |
| `mcp_tool` | a tool of a connected tool server | `server` · `tool` · `input` |
| `prompt` | one model call that judges the event | `prompt` (with `$ARGUMENTS` for the event's JSON) · `model` |
| `agent` | a subagent that checks conditions before answering; experimental | `prompt` · `model` |

Every handler also takes `timeout` (seconds; by default 600 for a command, 30 for a prompt, 60 for an agent, and
shorter on a few events such as `UserPromptSubmit` and `SessionEnd`),
`statusMessage`, `if` (one permission-rule expression such as `Bash(git *)` or `Edit(*.ts)`, on tool events only), and
`once` (run once a session; honored in a skill's frontmatter).

**By what the matcher filters.** A matcher of `"*"`, `""` or none matches everything; one made only of letters,
digits, `_`, `-`, spaces, `,` and `|` is an exact name, or a list of exact names separated by `|` or `,`; anything
else is a regular expression. So `mcp__memory` is an exact name that matches no tool, and `mcp__memory__.*` matches
every tool of that server. On `FileChanged` and `StopFailure` only letters, digits, `_` and `|` count as exact.

| events | the matcher is tested against | examples |
|---|---|---|
| the tool events | the tool's name | `Bash` · `Edit\|Write` · `mcp__.*` |
| `SessionStart` | how the session began | `startup` · `resume` · `clear` · `compact` · `fork` |
| `Setup` | which flag set it off | `init` · `maintenance` |
| `SessionEnd` | why it ended | `clear` · `resume` · `logout` · `prompt_input_exit` · `other` |
| `Notification` | the kind of notification | `permission_prompt` · `idle_prompt` · `auth_success` · `agent_needs_input` · `agent_completed` |
| `SubagentStart` · `SubagentStop` | the agent's type | `general-purpose` · `Explore` · `Plan` · a custom agent's name |
| `PreCompact` · `PostCompact` | what set it off | `manual` · `auto` |
| `PreModelSwitch` · `PostModelSwitch` | the model switched to | `.*opus.*` |
| `ConfigChange` | which configuration changed | `user_settings` · `project_settings` · `local_settings` · `policy_settings` · `skills` |
| `DirectoryAdded` | how the folder was added | `slash_command` · `register_repo_root` |
| `FileChanged` | file names | `.envrc\|.env` |
| `StopFailure` | the kind of error | `rate_limit` · `authentication_failed` · `billing_error` · `server_error` · `max_output_tokens` |
| `InstructionsLoaded` | why the file loaded | `session_start` · `nested_traversal` · `path_glob_match` · `include` · `compact` |
| `UserPromptExpansion` | the command's name | a skill's or command's name |
| `PreSkillShellCommand` | the tool that runs the line | `Bash` · `PowerShell` |
| `Elicitation` · `ElicitationResult` | the tool server's name | a configured server's name |
| `UserPromptSubmit` · `Stop` · `PostToolBatch` · `TeammateIdle` · `TaskCreated` · `TaskCompleted` · `CwdChanged` · `MessageDisplay` · the worktree events | nothing; they always fire | |

**By what the answer does.** Exit code 0 is success, and stdout is read for JSON. Exit code 2 blocks: stderr is given
to the model as the reason. Any other code is an error that blocks nothing, unless the handler sets
`onFailure: "block"`. What a block means depends on the event:

| event | exit code 2 |
|---|---|
| `PreToolUse` | the tool call does not run |
| `PermissionRequest` | nothing: it is not read as a decision; this event allows or denies through the JSON it prints, `hookSpecificOutput.decision.behavior` |
| `UserPromptSubmit` · `UserPromptExpansion` | the prompt is not processed |
| `Stop` · `SubagentStop` | the agent does not stop; it reads the reason and goes on |
| `TeammateIdle` | the teammate does not go idle |
| `TaskCreated` · `TaskCompleted` | the task is not created or not completed |
| `PreCompact` · `ConfigChange` | the compaction or the change does not happen (a change to policy settings cannot be blocked) |
| `PreModelSwitch` | the model is not switched |
| `PreSkillShellCommand` | the shell line does not run, and the skill loads without its output |
| `Elicitation` · `ElicitationResult` | the request is declined, or the response is blocked |
| `WorktreeCreate` · `WorktreeRemove` | any non-zero code makes the creation, or the removal, fail |
| `PostToolBatch` | the loop stops before the next model call |
| `PostToolUse` · `PostToolUseFailure` | nothing is undone; the message reaches the model |
| `SessionStart` · `SessionEnd` · `SubagentStart` · `CwdChanged` · `FileChanged` · `PostCompact` · `PostModelSwitch` | nothing; the message is shown to the person only |
| `Setup` · `Notification` · `PermissionDenied` · `StopFailure` · `InstructionsLoaded` | nothing; the code and the message are ignored |

A `PreToolUse` handler can answer more finely in JSON, with `hookSpecificOutput.permissionDecision` set to `allow`,
`deny`, `ask` or `defer` and a `permissionDecisionReason`; where several handlers disagree, deny outranks defer, defer
outranks ask, ask outranks allow. `defer` exists only in `-p` mode: the tool does not run, the turn ends with the
result's `stop_reason` set to `tool_deferred` and the waiting call in `deferred_tool_use`; the calling program gets
an answer from a person and resumes the session, where the same call fires the hook again and the hook answers
`allow` with the answer in `updatedInput`.

**The other answers in JSON.** `UserPromptSubmit`, `PostToolUse`, `PostToolBatch`, `Stop`, `SubagentStop`,
`ConfigChange` and `PreCompact` take a top-level `"decision": "block"` with a `reason`; leaving `decision` out lets
the action go on. `hookSpecificOutput.additionalContext` puts a string in front of the model, on `SessionStart` and
`UserPromptSubmit` among others; it and a hook's plain stdout are cut at 10,000 characters, and it reads best as a
statement of fact about the project, never as a command. `PreToolUse` can replace a tool's arguments with
`updatedInput`, and `PostToolUse` a tool's result with `updatedToolOutput`.

**What a command handler reads on stdin.** Always `session_id`, `transcript_path`, `cwd`, `hook_event_name` and
`permission_mode`; on tool events also `tool_name`, `tool_input` and `tool_use_id`; inside a subagent also `agent_id`
and `agent_type`.

**By place.**

| place | reach |
|---|---|
| `~/.claude/settings.json` | every project of the user |
| `.claude/settings.json` | one project, committed |
| `.claude/settings.local.json` | one project, one person |
| managed policy settings | the organization |
| a plugin's `hooks/hooks.json` | wherever the plugin is enabled; the file wraps the same shape in a top-level `hooks` key, with an optional `description`, and fails to load without that wrapper |
| a skill's or subagent's `hooks:` frontmatter | only while that skill or subagent is active |

**Paths available to a handler.** `$CLAUDE_PROJECT_DIR` is the project's root; `${CLAUDE_PLUGIN_ROOT}` and
`${CLAUDE_PLUGIN_DATA}` are a plugin's install folder and its data folder; `CLAUDE_ENV_FILE`, on `SessionStart`,
`Setup`, `CwdChanged` and `FileChanged`, is a file whose appended lines become the session's environment;
`$CLAUDE_CODE_REMOTE` is `"true"` in a remote web session and unset in the local command line.

**Seeing them.** `/hooks` in a session is a read-only list of every hook, its matcher, its handler and the file it
came from. Edits to a settings file are picked up by a file watcher; hooks in a project's settings wait for the
workspace to be trusted.

## The ecosystem patterns

- **Prompts suggest, hooks enforce.** Anything stated in the instruction file or a skill that must never be broken is
  restated as a hook. See `patterns`.
- **One hook keeping state for the others.** Hooks share nothing, so one of them owns a state file: it records what
  happened, and the others (or it, on a later event) read that file and block what is out of order. With exit code 2
  this makes a state machine over the session: no commit before the tests ran, no edit before the design was read.
- **Every door to one outcome.** A file is changed by `Edit`, `Write` and `NotebookEdit`, and also by any `Bash`
  command that redirects, copies, moves or deletes. A rule that a folder is never written therefore matches the edit
  tools by their file path and `Bash` by its command text. Command text can only be searched, so the `Bash` side is
  a best effort, and where the rule must be absolute a permission deny rule or the sandbox closes what a hook cannot.
- **Checking the work as it is made.** A `PreToolUse` hook on `Edit` runs a checker and blocks an edit that fails it,
  so the model sees the violation while working, not afterwards.
- **A hook calling a tool server.** An `mcp_tool` handler on `PostToolUse` sends each write to an outside system: a
  scanner, a log, an index.
- **Hook or another part.** A reaction to an event is a hook. An action a person starts is a slash command. Knowledge
  is a skill. A new capability is a tool server.
- **Holding a team to a standard.** `TaskCompleted`, `TaskCreated` and `TeammateIdle` hooks are the quality gates of a
  team.

## Its sources

- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/hooks-guide

## Below it

Nothing is beneath this node.
