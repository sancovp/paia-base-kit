# compilation-system — how a compile method is written, kept and found

## What it is

A compile method is the exact steps to make one thing, fitted to the case at hand. It is one node of a compile tree.
It commands: every sentence tells the reader what to decide, what to write, where, in what order, or how to check. It
never says what the thing is; that is the thing's understanding, described by `understanding-system`.

The compilation system is the set of compile trees an agent can reach, and the rule that ties each method to an
understanding: a method's first step opens one understanding, named by its place in an understand tree.

## Its types

**The five sections of a method**, as `##` headings in this order:

| section | what it holds |
|---|---|
| `First` | the one understanding to open before anything else, named by its place, in backticks: `` `claude-code/hooks` `` |
| `What to decide` | the choices the understanding leads to and the steps need: which type, which event, which scope, which place on disk |
| `The steps` | numbered; exactly what to write, where, and in what order, each step fitted to the choices made |
| `The check` | how to see that the made thing loads and behaves: what to run, what to look for, what a failure looks like |
| `Its aids` | toolkits from Claude Code's own maker that cover a step, named as one way to do that step where they are installed; the method stands without them |

A method with nodes beneath it adds a last section, `Below it`, one line a node. The file opens with one `#` line: the
node's name, a dash, and one line saying what is made.

**A method for one thing and a method for a system.** A part's method makes that part. A system's method composes: it
decides which parts the goal needs, then sends the reader to each part's method in order, then tests and packages the
whole.

**How a tree is kept.** As an understand tree is: a skill's folder, a node a folder holding `node.md`, the root
`SKILL.md` listing the first level.

**The trees.**

| tree | where | who can add to it |
|---|---|---|
| the canonical tree | the skill `compile-something` of the plugin `paia-base-kit` | a version of the plugin |
| a user's own tree | a skill of the user's named `<their name>s-compile-something` | the user's agent, at any time |

A method in a user's own tree may name an understanding of the canonical tree as its first step, so a new way of
making a thing the plugin already describes needs no second description.

## The ecosystem patterns

- **The edge.** Each method names exactly one understanding; an understanding a thing can be made from has a method
  naming it. A method whose understanding does not exist is not a method yet: the understanding is written first.
- **A hand-off begins at `First`.** A method that sends its reader to another method sends them to that method's
  `First`. The understanding read for the one does not stand in for the other's, so a system made of five parts opens
  five understandings.
- **Decide, then do.** The choices are gathered in one section before the steps so the steps can be written
  unconditionally for the choices made.
- **A check that can fail.** A method's check names something to run or open and what a failure looks like. "Confirm
  it works" is not a check.
- **One sitting.** A method is something an agent reads and follows in one session. A procedure whose position must
  be tracked from session to session needs a runner and a record, and belongs to a layer that has them.
- **The system describes itself.** This node is the understanding of methods, and `compile-something method` is the
  method for writing one.

## Its sources

- the plugin `paia-base-kit` itself: the skill `compile-something` and every page of its tree, each written to the shape this
  page describes, are the worked examples of a compile method

## Below it

Nothing is beneath this node.
