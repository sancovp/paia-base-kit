# teams — several sessions working at once, messaging each other

## What it is

An agent team is several Claude Code sessions working on one job at the same time. One session, the lead, creates the
team and starts the others, the teammates. Each teammate is a full session with its own context window. They share a
task list and message each other directly, coordinating without the lead in between.

Teams are experimental and off by default; the environment variable `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` turns
them on. They do not start in `-p` mode.

While teams are turned on, ordinary delegation changes too: a subagent the lead's session starts with a name
launches as a teammate, so a team can form without being asked for.

A team gives parallel work with direct communication. It costs a full context per member, and it gives no memory
across teams: when the session ends the team is gone, and what it learned survives only in files it wrote.

| | subagents | a team |
|---|---|---|
| where they run | inside one session | as separate sessions |
| who they talk to | the session that started them, which receives each result; those it named can also message each other | each other, by name |
| what they share | nothing | a task list |
| fits | handing off one task | several workers who must coordinate |

## Its types

**The pieces of a team.**

| piece | what it is | where it lives |
|---|---|---|
| the lead | the session that made the team; fixed for the team's life | the person's own session |
| a teammate | a session the lead started, with a name and a prompt | its own process |
| the task list | tasks, each pending, in progress or completed, with owners and dependencies; the lead assigns a task or a teammate claims the next unassigned one, and a teammate does not claim a task still blocked by another | `~/.claude/tasks/{team}/`, which stays on disk after the session |
| the mailbox | messages sent to one named teammate with `SendMessage` | `~/.claude/teams/{team}/inboxes/` |
| the team's config | its members | `~/.claude/teams/{team}/config.json`, removed automatically when the session ends: a team has no separate clean-up step |

**By how a teammate is defined.** With a prompt written by the lead when it starts the teammate, or from a subagent
definition by name ("start a teammate using the `security-reviewer` agent type"), whose `tools`, `model` and body
apply.

**By display.** In-process, all teammates inside the lead's terminal; or split panes, one pane each, which needs tmux
or iTerm2. The setting `teammateMode` chooses.

**By how members coordinate.** Two architectures, which differ in what carries the coordination:

| | direct messaging | indirect, through shared state |
|---|---|---|
| members | teammates of one team | separate sessions that never message |
| what carries coordination | messages between named members | one file every member reads and writes through a script |
| fits | work where members must evaluate or challenge each other | economies, queues, long-lived agents with their own identities |

**The hooks of a team.** `TeammateIdle`, `TaskCreated` and `TaskCompleted`; each, with exit code 2, refuses the idle,
the creation or the completion and gives its reason to the member.

**Its limits.** An in-process teammate is not restored by `/resume`. Task status can lag behind the work. Shutdown is
slow, since each member finishes its current request. One team per session. A teammate cannot start a team. The lead
cannot be changed.

## The ecosystem patterns

- **Messages are pointers, files are the truth.** A member writes its output to a file and sends the next member one
  line naming that file. Full content sent through messages fills contexts and is lost at compaction; a file can be
  read again by anyone, at any time.
- **The lead coordinates and never relays.** Members message each other directly. A lead that receives each output
  and passes it on fills its own context, compacts, and breaks the chain. The lead watches the task list and steps in
  only on a problem.
- **The observer stack with a fixed top observer.** A worker, an observer that draws lessons from the worker's
  record, and a top observer that judges how the observing was done and whose own instructions never change. See
  `patterns`.
- **Coordination through one shared file.** Sessions that never message, each acting through one script on one state
  file. See `patterns`.
- **Several attempts at one task, and a judge.** Members solve the same brief independently and the lead selects the
  best answer. See `patterns`.
- **A producer and a critic.** Two members go round on one artifact until the critic passes it. See `patterns`, under
  the scoring subagent.
- **Task dependencies as the order.** A task blocked by another is not picked up by a teammate until that one
  completes, which keeps the sequence of a cycle without the lead relaying.
- **Files as the way back.** A member that loses its context reads the state file to learn where the team is, then its
  own role's file, then the task list, and goes on.
- **Compounding.** A team is one-shot unless something it wrote is loaded by the next one: a skill folder that
  outlives the team is what makes the second run better than the first.

## Its sources

- https://code.claude.com/docs/en/agent-teams

## Below it

Nothing is beneath this node.
