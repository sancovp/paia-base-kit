# team — set up and run an agent team

## First

Open the understanding `claude-code/teams` with the skill `understand-something`, and read it whole.

## What to decide

- **Whether it is a team.** The work divides into parts that run at once, and the workers must talk to each other.
  Parts that only report back are subagents (`compile-something claude-code/subagent`, begun at its own `First`).
- **Which architecture.** Members that must evaluate or challenge each other: one team with direct messaging.
  Long-lived independent sessions around one shared resource: coordination through one shared file. The second is
  built as a system, by `compile-something claude-code/system`, begun at its own `First`; the steps below are for the first.
- **The members.** For each: a name, its one job, what it reads, what it writes, and whom it messages when done. Three
  to five members; each costs a full context.
- **The files.** One state folder; in it one file for where the team is, and one output file per member per round.
- **The order.** Which tasks wait on which.
- **Whether it compounds.** If the team should be better next time, which file outlives it and who writes it.

## The steps

1. Turn teams on: put `"env": {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"}` in the settings file (project
   `.claude/settings.json` or user `~/.claude/settings.json`), then start a new interactive session. Teams do not
   start in `-p` mode.
2. Make the state folder in the project, for example `.team/<team>/`, and in it `pipeline.json` holding the round
   number and the current phase. The lead is the only writer of this file.
3. For each member with a lasting role, write a subagent definition (`compile-something claude-code/subagent`, begun at its own `First`) whose body states:
   its job; the file it reads; the file it writes; and this protocol, word for word in meaning: "Write your full
   output to your file. Then send the next member one line naming that file. Never send the content itself. Send to
   the member directly, not to the lead."
4. As the lead, create the team and start each member by name, from its definition or with a full prompt carrying the
   same four things.
5. Create the tasks with their dependencies, each owned by one member: the second task blocked by the first, the
   third by the second. A blocked task cannot be claimed early, so the order holds without you relaying.
6. Run a round. As lead: watch the task list, update `pipeline.json` when a phase completes, and step in only when a
   member is stuck. Do not receive and forward members' outputs.
7. To hold a standard, add a `TaskCompleted` hook (`compile-something claude-code/hook`, begun at its own `First`) that checks the member's output file and
   exits 2 with the reason when it falls short.
8. For a team that compounds: after the round, have one member (or yourself, after the others shut down) turn the
   round's lessons into edits of the files the next team loads: a skill, or a member's definition.
9. Shut the team down before starting another: ask each member to finish and wait until each has stopped. The
   team's own folder is removed when the session ends; its task list stays on disk. One team per session.

## The check

1. The team exists: the lead can list its members, and each responds to a message.
2. Messages are pointers: after a round, each member's output is in its file, and the messages between members are
   one line each. Content in messages means step 3's protocol is missing from that member's prompt.
3. The lead did not relay: the lead's context holds task updates, not members' outputs.
4. The order held: no task was claimed before the one blocking it completed.
5. Recovery: tell one member to forget its context and rehydrate. It reads `pipeline.json`, then its own files, then
   the task list, and continues from the current phase.
6. For a compounding team: the file that outlives it changed, and a new team's first round uses the change.

## Its aids

None is needed. A teammate's role can come from any installed subagent definition.

## Below it

Nothing is beneath this node.
