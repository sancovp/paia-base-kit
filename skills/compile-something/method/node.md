# method — write a new compile method into a compile tree

## First

Open the understanding `compilation-system` with the skill `understand-something`, and read it whole: the five
sections of a method, the edge to its understanding, and the trees.

## What to decide

- **The thing made.** Its name as a node, in the singular: the thing one run of the method produces (`hook`,
  `release-note`).
- **Its understanding.** The one understanding this method opens first, by its place in an understand tree. It may be
  in the canonical tree or in the user's own. If none exists, stop and write it first:
  `compile-something understanding`, begun at its own `First`. A method is never written without one.
- **Whether a method exists already.** Look in the canonical tree (the skill `compile-something`) and in the user's
  own. If one is there, change it; do not write a second.
- **Which tree.** The user's own compile skill, `<name>s-compile-something`, unless you are developing the plugin
  `paia-base-kit` itself.
- **Its parent.** The node whose kind of thing this is; the same path its understanding has in the understand tree
  is the usual choice.
- **Whether the steps are known.** You have made the thing at least once and it worked. A method records steps that
  were done, not steps imagined.

## The steps

1. Find the user's pair: look through the skills this session lists for names ending `s-understand-something` and
   `s-compile-something`. Whichever of the two skills is missing, make it as steps 1 to 3 of
   `compile-something understanding` say, begun at its own `First`, before going on.
2. Open the understanding decided above and read it whole. List the choices it leads to: every type, scope, place
   or option of the thing that changes what gets written.
3. Make the node's folder under its parent in the compile skill: `mkdir -p <compile skill>/<path>/<thing>`.
4. Write `<thing>/node.md` with exactly these headings, in this order:

   ```markdown
   # <thing> — <one line saying what is made>

   ## First

   Open the understanding `<its path>` with the skill `<the understand skill that holds it>`, and read it whole.

   ## What to decide

   ## The steps

   ## The check

   ## Its aids

   ## Below it

   Nothing is beneath this node.
   ```

5. In `First`, write the understanding's path in backticks as the first backticked thing in the section, and name the
   skill that holds it: `understand-something` for the canonical tree, the user's understand skill for their own.
6. In `What to decide`, write one item per choice from step 2: the choice, the options, and how to pick.
7. In `The steps`, number them. Each step says exactly what to write or run and where, with the real file path and a
   literal example of the content. Write commands only: no sentence that explains what the thing is. Where a
   step sends the reader to another method, name it as `compile-something <its path>` and say it is begun at its own
   `First`.
8. In `The check`, write what to run or open, what a pass looks like, and what each likely failure means. Include one
   check that the made thing loads and one that it behaves.
9. In `Its aids`, name any installed toolkit that does one of the steps, and which step. If there is none, write
   "None is needed."
10. Add the node's one line to its parent: in the parent's `Below it`, or under `## The first level` in the compile
    skill's `SKILL.md`: `` - `<thing>` — <what the method makes> ``.

## The check

1. The file is at `<compile skill>/<path>/<thing>/node.md` and has the headings in order.
2. `First` names an understanding that exists: open that path and confirm the file is there.
3. The method restates nothing: no sentence in it defines the thing.
4. Its parent lists it.
5. It works for someone else. In a fresh session, ask for the thing to be made, in a person's words. The agent opens
   the method, opens the understanding first, follows the steps, and the result passes the method's own check. Every
   place the fresh agent hesitated or guessed is a step to make more exact.

## Its aids

- the skill `skill-creator`, where installed, for testing that the pair's compile skill is chosen for a request to
  make the thing.

## Below it

Nothing is beneath this node.
