# understanding — write a new understanding into an understand tree

## First

Open the understanding `understanding-system` with the skill `understand-something`, and read it whole: the five
sections, how a tree is kept, and where a new node goes.

## What to decide

- **The thing.** Its name as a node: lowercase, hyphens, the plural or the general form (`hooks`, `release-notes`).
- **Whether it exists already.** Look in the canonical tree (the skill `understand-something`) and in the user's own
  tree. If it is there, change that node; do not write a second one.
- **Which tree.** You are working for the person who installed the plugin: their own tree. Only when you are
  developing the plugin `paia-base-kit` itself does a node go into its canonical tree, in a version of the plugin.
- **The user's name for their pair.** If the pair does not exist yet, ask the user what name to use, once. Write it
  in lowercase, then `s-`: for Ada, `adas-understand-something` and `adas-compile-something`. Keep the rule for a name
  that already ends in s (`chriss-`), so the pair is always found by its ending.
- **Where the user keeps skills.** `~/.claude/skills/` for a pair that follows them everywhere (the usual choice), or
  the project's `.claude/skills/` for one that belongs to a project.
- **Its parent.** The node it is a kind of, in the tree it goes into. In the user's own tree: a node already there
  that the thing is a kind of; when there is none, the thing is a first-level node.
- **Its sources.** The documentation you will compile it from. Read it before writing; do not write from memory.

## The steps

1. Find the user's pair: look through the skills this session lists for names ending `s-understand-something` and
   `s-compile-something`. If both exist, go to step 4. If one exists, take the user's name from it and make only the
   missing one, by step 2 or step 3.
2. Make the pair's understand skill. Create `<skills place>/<name>s-understand-something/SKILL.md` with exactly this
   text, `<name>` and `<Name>` filled in:

   ```markdown
   ---
   name: <name>s-understand-something
   description: <Name>'s own understandings: what a thing is, its types and the patterns it is used in, for the things <Name> has added. Use for any thing the skill understand-something of paia-base-kit does not hold. Pass the name of the thing.
   argument-hint: "[thing]"
   ---

   # <name>s-understand-something

   The thing asked about: **$ARGUMENTS**

   These are <Name>'s own understandings. The canonical ones are in the skill `understand-something` of the plugin
   `paia-base-kit`; look there first for any Claude Code part.

   Each node is a folder in `${CLAUDE_SKILL_DIR}` holding one file, `node.md`. Open the node the name above points to,
   one level at a time: a first-level node at `${CLAUDE_SKILL_DIR}/<node>/node.md`, a node beneath it at
   `${CLAUDE_SKILL_DIR}/<node>/<child>/node.md`, as each node's `Below it` section lists.

   ## The first level

   ```

3. Make the pair's compile skill. Create `<skills place>/<name>s-compile-something/SKILL.md` with exactly this text:

   ```markdown
   ---
   name: <name>s-compile-something
   description: <Name>'s own compile methods: the exact steps to make the things <Name> has added. Use to make any thing the skill compile-something of paia-base-kit has no method for. Pass the name of the thing to make.
   argument-hint: "[thing to make]"
   ---

   # <name>s-compile-something

   The thing to make: **$ARGUMENTS**

   These are <Name>'s own compile methods. The canonical ones are in the skill `compile-something` of the plugin
   `paia-base-kit`; look there first for any Claude Code part.

   Each node is a folder in `${CLAUDE_SKILL_DIR}` holding one file, `node.md`. Open the node the name above points to,
   one level at a time: a first-level node at `${CLAUDE_SKILL_DIR}/<node>/node.md`, a node beneath it at
   `${CLAUDE_SKILL_DIR}/<node>/<child>/node.md`, as each node's `Below it` section lists.

   Do a method's `First` section before anything else: it names the understanding to open and the skill that holds
   it. Then decide what `What to decide` asks, do `The steps` in order, and run `The check`.

   ## The first level

   ```

   Both skills start with nothing under `## The first level`; each node added later puts its one line there.
4. Make the node's folder under its parent in the understand skill: `mkdir -p <understand skill>/<path>/<thing>`.
5. Write `<thing>/node.md` with exactly these headings, in this order:

   ```markdown
   # <thing> — <one line saying what it is>

   ## What it is

   ## Its types

   ## The ecosystem patterns

   ## Its sources

   ## Below it

   Nothing is beneath this node.
   ```

   Fill each section as the understanding you opened describes it. Write description only. Wherever you find
   yourself writing an instruction ("run", "create", "add"), cut it and keep it for the method.
6. Add the node's one line to its parent: in the parent's `Below it` section, or, for a first-level node, under
   `## The first level` in the skill's `SKILL.md`: `` - `<thing>` — <what the node describes> ``. If the parent said
   "Nothing is beneath this node.", replace that sentence with the line.
7. Tell the user where the node is, and that its method, if the thing can be made, is written next with
   `compile-something method`, begun at its own `First`.

## The check

1. The file is at `<understand skill>/<path>/<thing>/node.md` and has the five headings in order.
2. No section is empty, and `Its sources` names what you actually read.
3. It holds no steps: reading it again, no sentence tells the reader to do something.
4. Its parent lists it: the one line is in the parent's `Below it`, or in the `SKILL.md`'s first level.
5. It is found. If the pair was just made, run `/reload-skills`. Then, in a fresh session, ask what the thing is
   without saying where it is kept. The agent opens the user's understand skill and answers from the node. If the
   agent does not find the skill, its description lacks the words to match: say in it what kinds of thing it holds.

## Its aids

- the skill `skill-creator`, where installed, tests whether the pair's descriptions are chosen for sample requests.

## Below it

Nothing is beneath this node.
