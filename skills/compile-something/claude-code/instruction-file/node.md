# instruction-file — write or repair a `CLAUDE.md` and its rule files

## First

Open the understanding `claude-code/instruction-file` with the skill `understand-something`, and read it whole.

## What to decide

- **Whose file.** The whole project's, committed (`./CLAUDE.md`); one person's in this project (`./CLAUDE.local.md`);
  one person's everywhere (`~/.claude/CLAUDE.md`).
- **What belongs in it.** List every statement you intend to write, then sort each:
  - true in every session of this scope → the instruction file;
  - true only for some paths → a rule file with `paths:`;
  - a procedure for one kind of task → a skill (`compile-something claude-code/skill`, begun at its own `First`), with one line in the file pointing at it;
  - a rule that must never be broken → a hook (`compile-something claude-code/hook`, begun at its own `First`), with one line in the file stating the rule.
- **New or existing.** If a file exists, read it whole before changing it.

## The steps

1. Find what already loads. In the project's root run `ls CLAUDE.md CLAUDE.local.md .claude/CLAUDE.md .claude/rules 2>/dev/null`,
   and check the folders above it and `~/.claude/CLAUDE.md`. Everything found is joined with what you write, so do not
   repeat it and do not contradict it.
2. Write the file at the place decided. Keep it short enough to be read whole each session. Use this order:
   1. what the project is, in two or three lines;
   2. the commands that matter: how to install, build, test, run, each as the exact command;
   3. the layout: one line per top folder a newcomer must know;
   4. the conventions: each one specific and checkable ("use 2-space indentation", never "format code properly");
   5. pointers: one line for each skill, rule file or longer document, saying when to open it.
3. Write each statement as a plain instruction. Give the reason where the reason changes how it is applied.
4. For each path-scoped statement, write a rule file `.claude/rules/<topic>.md`:

   ```markdown
   ---
   paths:
     - "src/api/**/*.ts"
   ---

   API handlers validate their input with the shared schema before any other work.
   ```

5. Where one file would grow long, move a block into its own file and import it with a line `@docs/that-file.md`,
   the path written relative to the file holding the line.
6. Remove anything that restates what a tool already enforces, and any statement you cannot make specific.

## The check

1. Start a new session in the project and run `/memory`. Every file you wrote is listed. A missing file is at the
   wrong path or is kept out by a `claudeMdExcludes` setting.
2. In that session ask a question whose answer is only in the file ("what command runs the tests?"). The answer
   matches the file. A wrong or hedged answer means the statement is buried or vague: shorten the file or sharpen the
   line.
3. For a rule file with `paths:`, have the session read a matching file, then ask about the rule; it is known. Before
   any matching file is touched, it is not.

## Its aids

- `/init` writes a first `CLAUDE.md` from the codebase, which you then cut down and correct by the steps above.

## Below it

Nothing is beneath this node.
