# slash-command — make a command a person types

## First

Open the understanding `claude-code/slash-commands` with the skill `understand-something`, and read it whole.

## What to decide

- **Whether it is a command at all.** A command is for a moment a person chooses. If the agent should start it, make
  a plain skill; if it reacts to an event, make a hook.
- **Its name.** What the person will type: short, a verb or a verb and a noun (`/deploy`, `/fix-issue`).
- **Its form.** A skill folder (the current form, and the one to use when it needs files beside it) or one flat file
  in a `commands/` folder (enough for a few lines of prompt).
- **Its place.** One project: `.claude/skills/<name>/SKILL.md` or `.claude/commands/<name>.md`. The user everywhere:
  `~/.claude/skills/<name>/SKILL.md`. A plugin: `<plugin>/skills/<name>/SKILL.md`, typed as `/<plugin>:<name>`.
- **Whether only a person may start it.** Yes for anything with side effects (a deploy, a commit, a message sent).
- **Its arguments.** What is typed after the name, and what the command does when nothing is.
- **What it hands off to.** The skill, subagent or tool server that does the real work, if there is one.

## The steps

1. Write the file at the place decided. As a skill:

   ```markdown
   ---
   name: fix-issue
   description: Fix a GitHub issue by number, from reading it to a tested change.
   argument-hint: "[issue-number]"
   disable-model-invocation: true
   allowed-tools: Bash(gh issue view *) Bash(git status *)
   ---

   Fix GitHub issue $ARGUMENTS.

   1. Read it: `gh issue view $ARGUMENTS`.
   2. Find the code it concerns and state the cause before changing anything.
   3. Make the change, run the tests, and report what changed and what the tests said.

   If no issue number was given, ask for one and stop.
   ```

   As a flat file, `.claude/commands/fix-issue.md` holds the same text without the `name` field.
2. Keep `disable-model-invocation: true` if only a person may start it; remove that line otherwise.
3. Keep the body brief. State what to do in the order it is done; where the work lives elsewhere, name it and hand
   off ("use the `release-checker` subagent on the current branch").
4. Say what happens with no argument, and with a wrong one.
5. List in `allowed-tools` only the commands the steps run, so the command proceeds without a prompt for each.

## The check

1. Type `/` in a session: the command is offered with its description and hint. Not offered: wrong path, or malformed
   frontmatter. A new skill folder may need `/reload-skills`.
2. Type it with an argument. The agent does the steps, with the argument in place.
3. Type it with no argument. It does what step 4 says.
4. If it is for a person only: in a fresh session, ask in plain words for what the command does. The agent does not
   start the command by itself.

## Its aids

- the skill `command-development` of the plugin `plugin-dev`, where installed, covers command frontmatter and
  argument handling.

## Below it

Nothing is beneath this node.
