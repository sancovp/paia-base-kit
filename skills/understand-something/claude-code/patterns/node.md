# patterns — the named patterns made of Claude Code's parts alone

## What it is

A pattern is a way of combining Claude Code's parts that keeps turning out to work. Every pattern here is made only
of the eight parts and of plain files and text: nothing else is installed. Each is described by what it is made of,
what makes it work, and when it is the right one.

## Its types

### Prompts that suggest against hooks that enforce

Made of: the instruction file or a skill, and a hook.

Text tells the model a rule and the reason for it; a hook holds the rule as a program. The text makes the model
usually comply and understand the block when it comes; the hook makes non-compliance impossible. A rule stated only as
text is a hope. A rule held only by a hook is a wall the model walks into without knowing why. The pattern is both:
the statement in text, the same rule as a `PreToolUse` or `Stop` hook whose message repeats the reason and the remedy.

Right when: breaking the rule costs more than the occasional wrongly blocked action.

### One hook keeping state for the others

Made of: hooks, and one state file.

A hook run remembers nothing, so one hook owns a file. On each event it records what happened (which tool ran, which
file was read, whether the tests passed). The same hook, or others, read that file on later events and block what is
out of order with exit code 2. The file is the memory; the hooks are the transitions; together they are a state
machine over the session: no commit until the tests ran after the last edit, no edit to a file not yet read.

What makes it work: one writer of the state file, written atomically (write a temporary file, then move it into
place), and a block message that names the missing step.

### A subagent scoring another's output, and such scorers in a chain

Made of: subagents, and a stated threshold.

One agent makes a thing. A second, a scorer, does one job: read the thing against stated criteria and return a score
with its reasons. Below the threshold the reasons go back to the maker, which revises; at the threshold the work moves
on, to a person or to the next stage. The scorer stays simple, carries no state, and never makes.

Chained: an approved output becomes the input of the next maker and its own scorer (an approved report, then a post
written from it and scored). A person looks only at the stages whose threshold sends work to them.

What makes it work: criteria and threshold written down, and a typed result (a score and a list), so "is this good?"
becomes "is the score at least 8, and is the list of violations empty?".

As a team of two, the same loop is a producer and a critic working on one artifact: the critic messages the producer
directly with specific reasons, the producer revises, and only the final pass reaches the lead. A critic that keeps
the reasons it gave in a file needs fewer rounds over time.

### Several attempts at one task, and a judge

Made of: a team (or subagents), a shared folder, and stated criteria.

Several members are given the same brief and solve it independently, each writing its answer to its own file. A
judge, usually the lead, reads every answer when the members signal they are done, scores each against the criteria,
and selects the best. The search for a solution branches in parallel and one branch is kept.

Its kinds: one round, each member answering once and the judge picking; rounds with refinement, where the best answer
of a round is shown to every member, who improve on it for the next; and a ladder, where many members are judged in
groups and the winners judged again, which keeps any one judging small.

What makes it work: members who cannot see each other's work while they solve; criteria written before the answers
arrive (correctness, efficiency, novelty, clarity, weighted for the task); and the answers in files, so the judge
compares them side by side.

How it differs from scoring: a scorer and a maker go round on one artifact until it passes; here several artifacts
are made once each and one is chosen.

Right when: the space of solutions is wide and the best approach is not known in advance, or there are competing
hypotheses to test against each other.

### The observer stack with a fixed top observer

Made of: a team (or subagents), and files.

Three roles in a line and a fourth that runs after them:

1. the **worker** does the task and writes a record of how it went to a file;
2. the **observer** reads that record and writes the lessons about the task's domain into the worker's skill file;
3. the **top observer** reads the observer's analysis and judges how the observing was done, not the domain, writing
   lessons into the observer's skill file; its own instructions are fixed and nothing rewrites them;
4. the **editor**, after the cycles, turns the accumulated lessons into changes to the real skill files.

Each member sends the next a one-line pointer to its file and never the content, and messages it directly, not through
the lead. The next cycle's worker starts with the improved skills, so the stack compounds.

Why the top is fixed: without one member that does not change, the stack drifts. The observer "improves" in ways that
are not better, and the worker collects contradictory lessons. The fixed top is the ground the others are measured
against.

Right when: the same kind of task will be done many times and should get better each time.

### Coordination through one shared file

Made of: separate sessions, one state file, one script.

Several sessions, each in its own folder with its own identity, never message each other. Each acts by calling one
script, which validates the action and changes one shared state file. Everything the sessions know of each other they
read from that file.

What makes it work: every rule lives in the script and nowhere else; a member's identity comes from something it
cannot write (its folder's name), never from what it claims; each change to the state is atomic (written to a
temporary file, then moved into place), so a reader sees the old state or the new one and never half; anything that
merely shows the state stays free of rules.

Right when: the coordination is the state itself (a market, a queue, a board) and the members are long-lived and
independent.

### The smaller combinations

| combination | how it is written | right when |
|---|---|---|
| a skill with its own hook | `hooks:` in the skill's frontmatter | a rule must hold only while the skill is active |
| a skill run as a subagent | `context: fork` and `agent:` in the skill | the skill's work should not fill the main context |
| a subagent with skills loaded | `skills:` in the subagent | the worker needs domain knowledge from its first turn |
| a subagent with its own tool server | `mcpServers:` in the subagent | the worker needs tools the session does not carry |
| a subagent with memory | `memory:` in the subagent | the worker should learn across runs |
| a hook calling a tool server | a handler of type `mcp_tool` | an event should reach an outside system |
| a teammate from a subagent definition | the lead names the agent type | a team member needs a defined role |
| a plugin of several parts | one folder, one manifest | the combination is to be given to others |

## The ecosystem patterns

Choosing among them starts from what the goal needs:

| the goal needs | the part or pattern |
|---|---|
| a procedure a person starts | a skill, with `disable-model-invocation: true` if only a person may start it |
| something the agent does unprompted, which must hold | a hook, with text stating the rule |
| something the agent does unprompted, which should usually hold | a skill |
| work kept out of the main context | a subagent |
| a judgment made the same way every time | a scoring subagent |
| an order kept across a whole session | one hook keeping state, or a tool server holding the steps |
| several workers who must challenge each other | a team with direct messaging; the observer stack if it should improve |
| the best of several possible answers, when no one approach is known to be right | several attempts at one task, and a judge |
| several long-lived workers around one resource | coordination through one shared file |
| any of these, for other people | a plugin |

## Its sources

- https://code.claude.com/docs/en/hooks · https://code.claude.com/docs/en/sub-agents ·
  https://code.claude.com/docs/en/agent-teams · https://code.claude.com/docs/en/skills — the parts each pattern is
  made of; the patterns themselves are compositions and appear in no single page

## Below it

Nothing is beneath this node.
