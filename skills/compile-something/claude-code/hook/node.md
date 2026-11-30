# hook — make a hook: its script, its declaration, its test

## First

Open the understanding `claude-code/hooks` with the skill `understand-something`, and read it whole.

## What to decide

- **The event.** State what must happen as "when X, do Y", then find X in the understanding's table of events. To
  stop a tool call before it runs: `PreToolUse`. To react after one: `PostToolUse`. To add context to a prompt:
  `UserPromptSubmit`. To keep the agent from finishing too early: `Stop`. To set up a session: `SessionStart`.
- **Whether it blocks.** Check the understanding's table of what exit code 2 does for that event. An after-the-fact
  event cannot undo anything.
- **Every tool that can do it.** List each way the agent could cause what you are guarding. A file is written by
  `Edit`, `Write` and `NotebookEdit`, and also by a `Bash` command (a redirect, `cp`, `mv`, `rm`, `sed -i`). A hook on
  the edit tools alone does not see `Bash`. Decide whether the hook also covers `Bash` by searching its command text,
  and say in your report which ways are covered and which are not.
- **The matcher.** For a tool event, the tools just listed: one name (`Bash`), several (`Edit|Write|NotebookEdit|Bash`),
  or a pattern. Narrow further with `if` (`Bash(git push *)`) where only some calls matter.
- **The handler.** A `command` script for anything a program can decide. A `prompt` handler only where judging the
  event needs a model. `http` or `mcp_tool` where the event goes to a running service.
- **The place.** One project, shared: `.claude/settings.json`, script in `.claude/hooks/`. One person in one project:
  `.claude/settings.local.json`. The user everywhere: `~/.claude/settings.json`, script in `~/.claude/hooks/`. In a
  plugin: `hooks/hooks.json`, script under the plugin, reached as `${CLAUDE_PLUGIN_ROOT}/…`.
- **What it says when it blocks.** The reason, and what to do instead. The model reads this message and acts on it.

## The steps

For a `command` hook, which is the usual case:

1. Write the script at the place decided, for example `.claude/hooks/<name>.sh`. It reads the event as JSON from
   stdin, decides, and answers with its exit code. This one blocks edits under `build/`:

   ```bash
   #!/bin/bash
   input=$(cat)
   tool=$(printf '%s' "$input" | jq -r '.tool_name // empty')
   if [ "$tool" = "Bash" ]; then
     target=$(printf '%s' "$input" | jq -r '.tool_input.command // empty')   # a shell command: search its text
   else
     target=$(printf '%s' "$input" | jq -r '.tool_input.file_path // .tool_input.notebook_path // empty')
   fi
   case "$target" in
     build/*|*/build/*|*" build/"*|*">build/"*)
       echo "Changes under build/ are blocked: that folder is generated. Change the source and rebuild." >&2
       exit 2 ;;
   esac
   exit 0
   ```

   The `Bash` branch can only search the command's text. It refuses any command that names a path inside the folder,
   a read such as `cat build/x` included, and a command that reaches the folder without naming such a path
   (`cd build && touch a`) gets past it. Where that is not acceptable, narrow or widen
   the patterns to the commands the project really runs, and say so.

   Read only the fields the understanding lists for the event. Exit 0 to allow, exit 2 with the reason on stderr to
   block. Make every path through the script end in an explicit exit. If `jq` may be absent, write the script in
   Python and read stdin with `json.load(sys.stdin)`.
2. Make it executable: `chmod +x .claude/hooks/<name>.sh`.
3. Test the script alone, before declaring it, from the project's root, with one event that must block and one that
   must pass:

   ```bash
   echo '{"hook_event_name":"PreToolUse","tool_name":"Edit","tool_input":{"file_path":"build/out.js"}}' | .claude/hooks/<name>.sh; echo "exit=$?"
   echo '{"hook_event_name":"PreToolUse","tool_name":"Edit","tool_input":{"file_path":"src/app.js"}}' | .claude/hooks/<name>.sh; echo "exit=$?"
   ```

   The first prints the reason and `exit=2`; the second prints `exit=0`. Add one event for each other tool the hook
   covers, such as `{"tool_name":"Bash","tool_input":{"command":"echo x > build/out.txt"}}`. Fix the script until
   every one answers as it should.
4. Declare it. Open the settings file decided above (create it as `{}` if absent), and merge this in under `hooks`,
   keeping every hook already there:

   ```json
   {
     "hooks": {
       "PreToolUse": [
         {
           "matcher": "Edit|Write|NotebookEdit|Bash",
           "hooks": [
             { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/<name>.sh" }
           ]
         }
       ]
     }
   }
   ```

   In a plugin, the same object goes in `hooks/hooks.json` (the top-level `hooks` key is required there) and the
   command is `"${CLAUDE_PLUGIN_ROOT}/hooks/<name>.sh"`.
5. Confirm the file is still valid JSON: `python3 -m json.tool .claude/settings.json > /dev/null && echo valid`.
6. For a hook that must remember across events, give it one state file (for a project, under `.claude/`; for a
   plugin, under `${CLAUDE_PLUGIN_DATA}`), write it by writing a temporary file and moving it into place, and have the
   hook read it at the start of each run.

## The check

1. It is registered. In a session run `/hooks`: the hook is listed under its event with its matcher and the file it
   came from. Not listed means the JSON is malformed, the event's name is misspelled, or the project's settings are
   waiting for the workspace to be trusted.
2. It fires and blocks, by every way decided. Ask the agent to do the thing the hook forbids once per tool it covers:
   for a rule about files, once with the Write tool and once with a shell command. Each call is refused and the agent
   reports your message. If the call goes through: the matcher does not match the tool's name, the script is not
   executable, or it exits 1 where it should exit 2.
3. It lets the rest through. Ask for a nearby action that is allowed; it runs with no delay or message.
4. Run with `claude --debug` to see each hook's command, input and exit code when a result is unclear.

## Its aids

- the skill `hook-development` of the plugin `plugin-dev`, where installed, carries a schema validator and a test
  runner for hook scripts, which do steps 3 and 5.

## Below it

Nothing is beneath this node.
