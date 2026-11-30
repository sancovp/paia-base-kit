# skill — make a skill: its folder, its `SKILL.md`, its files

## First

Open the understanding `claude-code/skills` with the skill `understand-something`, and read it whole.

## What to decide

- **Its name.** Lowercase letters, digits and hyphens; what a person would type to ask for it (`review-pr`, not `rp1`).
- **Its place.** For the user everywhere: `~/.claude/skills/<name>/`. For one project, committed:
  `.claude/skills/<name>/`. Inside a plugin: `<plugin>/skills/<name>/`.
- **Who may call it.** Both the model and a person (no field); only a person, for anything with side effects to be
  timed (`disable-model-invocation: true`); only the model, for background knowledge (`user-invocable: false`).
- **Where it runs.** In the conversation (no field), or in a subagent so its work stays out of the main context
  (`context: fork` and `agent:`).
- **What it takes.** Whether it takes arguments, and what they are.
- **What it carries.** Whether it needs files beside `SKILL.md`: reference pages for detail, a template, a script for
  anything a program does more reliably than prose.

## The steps

1. Make the folder at the place decided: `mkdir -p <place>/<name>`.
2. Write the description first. It is what the model chooses by. One or two sentences: what the skill does, then when
   to use it, with the words a person would use when they need it. Put the most important use first; the listing cuts
   it at 1,536 characters.
3. Write `<place>/<name>/SKILL.md`: frontmatter between `---` lines, then the instructions.

   ```markdown
   ---
   name: <name>
   description: <what it does and when to use it>
   argument-hint: "[what to pass]"
   ---

   # <name>

   <what to do, as steps in the order they are done>
   ```

   Add only the fields decided above. Write the body as instructions to the agent that will follow them: numbered
   steps for a procedure, plain statements for knowledge. Use `$ARGUMENTS` where what the person passed belongs.
4. Keep `SKILL.md` under 500 lines. Put longer material in files beside it, and in the body say exactly when to open
   each ("for the field list, read `reference.md`"). Refer to the skill's own files as `${CLAUDE_SKILL_DIR}/<file>`.
5. For a script: put it in `<name>/scripts/`, make it executable, and write the exact command in the body
   (`python3 "${CLAUDE_SKILL_DIR}/scripts/check.py" <path>`). Run the script yourself once with real input before
   relying on it.
6. For a skill that must run without permission prompts, add `allowed-tools:` naming only what its steps use
   (`Bash(git status *) Bash(git diff *)`).

## The check

1. The skill is listed. In a session, the skill's name and description appear among the available skills; if it was
   just created and does not appear, run `/reload-skills`. A skill that never appears has a malformed frontmatter (a
   missing `---`, a tab, an unquoted colon in the description) or sits at the wrong path: the file must be exactly
   `<place>/<name>/SKILL.md`.
2. It runs when called. Type `/<name> <an argument>` (for a plugin's skill, `/<plugin>:<name>`). The agent follows the
   body, and the argument appears where `$ARGUMENTS` was.
3. It is chosen when it should be. In a fresh session, ask for the task in a person's words without naming the skill.
   The agent uses the skill. If it does not, the description lacks the words a person uses: rewrite it and try again.
4. It is not chosen when it should not be: ask for a nearby task it does not cover; the agent does not use it.

## Its aids

- the skill `skill-creator`, where installed, drafts a skill and tests its description against sample requests;
- the skill `skill-development` and the agent `skill-reviewer` of the plugin `plugin-dev`, where installed, review a
  skill's structure and description.

## Below it

Nothing is beneath this node.
