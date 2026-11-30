# understanding-system — how an understanding is written, kept and found

## What it is

An understanding is a compiled description of one thing: enough that an agent who reads it knows what the thing is,
can tell its kinds apart, and knows when it is the right thing to use. It is one node of an understand tree. It
describes and never instructs: a sentence that tells the reader to do something belongs to a compile method, which is
described by `compilation-system`.

The understanding system is the set of understand trees an agent can reach, and the two rules that keep them usable:
every understanding has the same five sections in the same order, and every tree is opened one level at a time.

## Its types

**The five sections of an understanding**, as `##` headings in this order:

| section | what it holds |
|---|---|
| `What it is` | the thing defined, with what it gives and what it does not give |
| `Its types` | the kinds of the thing, and every field, event or setting that tells them apart |
| `The ecosystem patterns` | how the thing is used with others: when it is the right part and when another is, and the named patterns it takes part in |
| `Its sources` | the documentation the understanding was compiled from |
| `Below it` | one line for each node beneath it: `` - `name` — what that node describes ``; a node with none says so |

The file opens with one `#` line: the node's name, a dash, and one line saying what the thing is.

**How a tree is kept.** A tree lives in the folder of a skill. A node is a folder named after its thing (lowercase,
hyphens), holding one file, `node.md`, and the folders of the nodes beneath it. The skill's `SKILL.md` lists the first
level, one line a node, and says how to open a node.

**The trees.** There are two kinds of understand tree, shaped identically:

| tree | where | who can add to it |
|---|---|---|
| the canonical tree | the skill `understand-something` of the plugin `paia-base-kit` | a version of the plugin |
| a user's own tree | a skill of the user's named `<their name>s-understand-something`, wherever their Claude Code keeps their skills | the user's agent, at any time |

**How a thing is found.** By its place: the first level is read from the root `SKILL.md`, one node is opened, its
`Below it` is read, and so on down. A thing the canonical tree does not hold is looked for in the user's own tree.

**Where a new node goes.** Under the node it is a kind of. A new Claude Code pattern goes under `claude-code`; a
thing unrelated to anything in the tree becomes a first-level node of the user's own tree. Nothing is added beside the
two root skills: a new topic is a node, never a new skill.

## The ecosystem patterns

- **Understanding before method.** Every compile method opens exactly one understanding as its first step. The
  understanding carries what the thing is so no method has to repeat it, and many methods can stand on one
  understanding.
- **One direction.** A method depends on its understanding; an understanding depends on no method. An understanding
  can exist with no method (a thing known and not yet makeable).
- **Description and command kept apart.** Sorting a mixed page is a matter of asking of each sentence: does it say
  what is so, or what to do? The first kind goes to the understanding, the second to the method.
- **Compiled from sources.** An understanding is written from the thing's documentation and from use, names its
  sources, and is rewritten when they change.
- **The system describes itself.** This node is an understanding of understandings, and the method
  `compile-something understanding` is how a new one is written.

## Its sources

- the plugin `paia-base-kit` itself: the skill `understand-something` and every page of its tree, each written to the shape this
  page describes, are the worked examples of an understanding

## Below it

Nothing is beneath this node.
