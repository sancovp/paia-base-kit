# subagent — make a subagent definition

## First

Open the understanding `claude-code/subagents` with the skill `understand-something`, and read it whole.

## What to decide

- **Whether it is a subagent.** The task is big enough to be worth a separate context, and its working detail is not
  needed afterwards. A small task is done in place. Knowledge alone is a skill.
- **Its one job.** One sentence. A subagent with two jobs is two subagents.
- **Its name.** Lowercase and hyphens, naming the role (`test-runner`, `migration-reviewer`).
- **Its place.** One project, shared: `.claude/agents/<name>.md`. The user everywhere: `~/.claude/agents/<name>.md`.
  A plugin: `<plugin>/agents/<name>.md`.
- **Its tools.** The fewest that do the job. A reviewer needs `Read, Glob, Grep`; give `Edit`, `Write` or `Bash` only
  to a subagent meant to change things.
- **Its model.** `inherit` unless the job is simple and frequent enough for a cheaper model, or hard enough to need a
  stronger one.
- **What it starts with.** Skills to preload (`skills:`), tool servers of its own (`mcpServers:`), a memory that
  lasts across runs (`memory:`), a worktree of its own if it edits code in parallel with others (`isolation: worktree`).
- **The steps it follows.** Where its job has more than a few steps, the steps exist first as a skill that was tried
  in the main session, and the subagent is given that skill (`skills:`); its body says to follow it.
- **What it returns.** The exact form of its final answer, since that is all the main session receives.

## The steps

1. Write the description. The main session decides whether to delegate by it. Say what the subagent does and when to
   use it, in the words of the situation ("Use after any change to files under `src/`").
2. Write the file at the place decided:

   ```markdown
   ---
   name: migration-reviewer
   description: Reviews database migration files for unsafe operations. Use whenever a file under migrations/ is added or changed.
   tools: Read, Glob, Grep
   model: inherit
   ---

   You review database migrations.

   When invoked:
   1. Read every migration file named in the task, whole.
   2. Check each against these rules: <the rules>.
   3. Report in this form, and nothing else:
      - VERDICT: SAFE or UNSAFE
      - one line per finding: file, line, the rule broken, the fix
   ```

3. Write the body as the subagent's whole briefing. It starts knowing nothing of the conversation: state its role,
   the steps it takes, the rules it applies, and the form of its answer.
4. Add only the fields decided above. For a scorer, state the criteria and the scale in the body and make the answer
   a score and its reasons.
5. If it must not do something, enforce it: leave the tool out of `tools`, or add a `hooks:` entry that blocks the
   call. Do not rely on the body saying "never".
6. For a plugin, leave out `permissionMode`, `mcpServers` and `hooks`: a plugin's subagent ignores them.

## The check

1. It is loaded. In a session, ask which subagents are available; yours is named with its description. A new file is
   picked up within seconds. Not there: the file is not at `<place>/<name>.md`, or its frontmatter lacks `name` or
   `description`.
2. It runs when named. Say "use the `<name>` subagent to …" with a real task. It runs, and its answer has the form
   the body specifies.
3. It is chosen unprompted. In a fresh session, create the situation its description names without naming it. The
   main session delegates to it. If not, put the situation's own words in the description.
4. It is held to its tools. Ask it for something outside them; it cannot do it, and says so.
5. Give it one case with a known right answer and one with a known wrong one; it tells them apart.

## Its aids

- the skill `agent-development` and the agent `agent-creator` of the plugin `plugin-dev`, where installed, draft a
  definition and validate its frontmatter.

## Below it

Nothing is beneath this node.
