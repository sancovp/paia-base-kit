# system — map a goal onto the parts it needs, make each, then test and package the whole

## First

Open the understanding `claude-code/patterns` with the skill `understand-something`, and read it whole: the named
patterns, the smaller combinations, and the table of what a goal needs.

## What to decide

- **The goal, as behaviors.** Rewrite the goal as a list of things that must happen, each in the form "when X, the
  system does Y" or "a person can do Z".
- **The part for each behavior.** Take each line through this, in order, and stop at the first yes:
  1. A person starts it by typing a name → a slash command (`compile-something claude-code/slash-command`, begun at its own `First`), which is a skill
     with `disable-model-invocation: true` when only a person may start it.
  2. It must happen or be prevented every time, with no exception → a hook, plus one line of text stating the rule.
  3. The agent should do it when the task calls for it → a skill.
  4. Its working detail should stay out of the main context, or it is a judgment made the same way each time → a
     subagent.
  5. It needs state across calls, validation, or an outside service → a tool server.
  6. Several workers must run at once and talk → a team.
  7. It is true in every session → a line of the instruction file.
- **The connections.** For each pair of parts that must work together, which combination from the understanding's
  table joins them (a skill carrying its own hook, a subagent with skills loaded, a hook calling a tool server).
- **What exists already.** Read the project's `.claude/` folder, its `CLAUDE.md` and its `.mcp.json`. Mark each needed
  part as present, to change, or to make.
- **Whether it ships.** If the system is for anyone else, it ends as a plugin.

## The steps

1. Write the map as a table and keep it in a file in the project, since the build may outlast one conversation:

   | behavior | part | file to make | connects to |
   |---|---|---|---|

2. Order the build so that nothing is made before what it depends on: tool servers and scripts first, then hooks and
   subagents, then the skills that call them, then the instruction file lines that point at them, a team last.
3. Make each part by its own method, one at a time: `compile-something claude-code/tool-server`,
   `compile-something claude-code/hook`, `compile-something claude-code/subagent`,
   `compile-something claude-code/skill`, `compile-something claude-code/slash-command`,
   `compile-something claude-code/instruction-file`, `compile-something claude-code/team`. Begin each method at its own `First`, opening that part's understanding even when you have already opened another's, and follow it through its own check before starting the
   next part. Mark the part done in the map.
4. Test each connection in the map: cause the first part to act and confirm the second responds (the skill's step is
   blocked by its hook; the subagent's answer is used by the skill; the hook's call reaches the server).
5. Test the whole. In a fresh session, give the original goal in a person's words and nothing else. Every behavior in
   the list happens.
6. If it ships, package it: `compile-something claude-code/plugin`, begun at its own `First`.

## The check

1. Every row of the map is marked done, and each part passed its own method's check.
2. Every connection passed step 4.
3. The fresh-session run of step 5 showed every behavior. For each behavior that did not happen, name its part and
   return to that part's method: a skill not chosen needs a better description; a hook that did not fire needs its
   matcher fixed; a subagent not delegated to needs its description fixed.
4. Nothing the system needs lives only in your memory of this conversation: the map file and the parts' files are
   enough for a new session to continue or repair it.

## Its aids

Each part's method names its own.

## Below it

Nothing is beneath this node.
