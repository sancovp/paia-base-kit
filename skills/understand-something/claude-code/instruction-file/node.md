# instruction-file — `CLAUDE.md` and the rules folder

## What it is

The instruction file is a Markdown file named `CLAUDE.md` whose text Claude Code loads into the context of every
session. It is where a project or a person states what is always true: what the project is, how it is built and
tested, the conventions to follow.

It gives one thing: text present from the first turn. It gives no check that the text was followed, no state, and no
enforcement. The model reads it as context, so a long or vague file is followed less well than a short, specific one.

## Its types

**By place.** Every file found is loaded and the texts are joined; none replaces another. They load from the broadest
to the most specific:

| place | path | who it reaches |
|---|---|---|
| managed policy | macOS `/Library/Application Support/ClaudeCode/CLAUDE.md` · Linux `/etc/claude-code/CLAUDE.md` · Windows `C:\Program Files\ClaudeCode\CLAUDE.md` | everyone on the machine; cannot be excluded |
| user | `~/.claude/CLAUDE.md` | every project of that user |
| project | `./CLAUDE.md` or `./.claude/CLAUDE.md` | everyone working in the project; committed |
| local | `./CLAUDE.local.md` | one person in one project; kept out of version control; loaded after the `CLAUDE.md` beside it |

**By when it loads.** The files of the starting folder and of every folder above it load at launch, from the
filesystem root downward. A `CLAUDE.md` in a folder below the starting folder loads later, on demand, when Claude
reads, writes or edits a file in that folder. No instruction file loads inside a session's scratchpad — the folder
`scratchpad` in a session's folder of Claude Code's own temporary folder, and every folder inside it — or inside a
folder named `.artifact-work`, wherever it stands: a project or a test seat made there runs with none of its
instructions. Anywhere else they load, Claude Code's temporary folder outside a scratchpad included.

**Imports.** A line `@path/to/file` inside an instruction file pulls that file in. A relative path is resolved against
the file that holds the line; an absolute path is allowed. Imports chain to a depth of four. An `@` inside a code span
or a fenced block is not an import.

**The rules folder.** `.claude/rules/` holds further Markdown files, found at any depth. A rule file with no
frontmatter loads at launch like the instruction file. A rule file whose frontmatter has `paths:` (glob patterns) loads
only when Claude works with a matching file.

**Settings and commands around it.** The setting `claudeMdExcludes` takes glob patterns over absolute paths and keeps
matching instruction files out of a session. `/init` writes a first `CLAUDE.md` from the codebase. `/memory` shows
which files are loaded and opens them. Where no `CLAUDE.md` exists in the working folder or above it, a file named
`AGENTS.md` is read in its place.

## The ecosystem patterns

- **Prompts suggest, hooks enforce.** An instruction such as "follow the REST conventions in `src/api/`" is a hope.
  The same rule as a hook on edits to `src/api/**` is a guarantee. The instruction file states the rule and why; a
  hook holds it where it must never break.
- **Short triggers pointing at real systems.** The file works best as a set of short, specific statements, each one
  pointing at where the detail lives: a skill for a procedure, a rule file for a path, a hook for enforcement.
- **Instruction file or skill.** Text needed in every session belongs in the instruction file. Text needed for one kind
  of task belongs in a skill, which costs context only when used.
- **Instruction file or rule file.** A statement true of the whole project sits in `CLAUDE.md`; a statement true of
  some paths sits in a rule file with `paths:`, so it loads only there.
- **A plugin carries none.** A `CLAUDE.md` at a plugin's root is not loaded. A plugin that must put standing
  instructions in front of a session does it with a skill or a `SessionStart` hook.

## Its sources

- https://code.claude.com/docs/en/memory

## Below it

Nothing is beneath this node.
