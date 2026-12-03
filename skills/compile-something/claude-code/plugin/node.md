# plugin — package parts as a plugin with its marketplace file

## First

Open the understanding `claude-code/plugins` with the skill `understand-something`, and read it whole.

## What to decide

- **What goes in.** List the parts: which skills, subagents, hooks, tool servers. Each part must already work by
  itself; a part not yet made is made first, by `compile-something claude-code/<that part>`, begun at its own `First`.
- **Its name.** Kebab-case. It becomes the prefix of every skill (`/<name>:<skill>`), so keep it short.
- **Its folder.** A folder of its own, usually the root of its own repository.
- **Its version.** Start at `0.1.0`; raise it with every release, since users receive an update only when it rises.
- **How it is distributed.** As its own marketplace (the marketplace file in the same folder, source `"./"`), as an
  entry in a marketplace kept elsewhere, or, to reach people on claude.ai, also submitted to the directory kept by
  Claude Code's maker (the understanding's last source says how).
- **What it needs on the machine.** Anything its hooks or servers call (`jq`, Python, Node). Say so in its README.
- **What plugins it needs.** Each goes in the manifest's `dependencies`, by name or by a version range of its own
  versions; the plugin's own marketplace lists each beside it, a dependency named by a range as a `url` source at its
  repository's HTTPS address, since a `github` source's tags are read over SSH and a person with no SSH key to GitHub
  is refused (`has no git tag satisfying`), while a `url` source at that address installs for anyone (the
  understanding says how a range resolves).

## The steps

1. Make the folder and the manifest's folder: `mkdir -p <name>/.claude-plugin`.
2. Write `<name>/.claude-plugin/plugin.json`:

   ```json
   {
     "name": "<name>",
     "description": "<what it does, in one or two sentences>",
     "version": "0.1.0",
     "author": { "name": "<author>" }
   }
   ```

3. Put each part at the plugin's root, never inside `.claude-plugin/`:
   - skills: copy each skill folder to `<name>/skills/<skill>/`;
   - subagents: copy each file to `<name>/agents/<agent>.md`, and remove `permissionMode`, `mcpServers` and `hooks`
     from its frontmatter;
   - hooks: create `<name>/hooks/hooks.json` holding `{"hooks": { … }}` with the hooks taken from the settings file,
     copy the scripts under `<name>/hooks/`, and rewrite every script path as `${CLAUDE_PLUGIN_ROOT}/hooks/<script>`;
   - tool servers: create `<name>/.mcp.json` holding `{"mcpServers": { … }}`, with paths as `${CLAUDE_PLUGIN_ROOT}/…`
     and secrets as `${VAR}`.
4. Search the plugin for anything tied to your machine and remove it: `grep -rn "$HOME\|/Users/\|/home/" <name>/`.
   Every path is relative to the plugin or uses `${CLAUDE_PLUGIN_ROOT}`. No secret is written in any file.
5. Write `<name>/.claude-plugin/marketplace.json` if the plugin is its own marketplace:

   ```json
   {
     "name": "<marketplace-name>",
     "owner": { "name": "<owner>" },
     "plugins": [
       { "name": "<name>", "source": "./", "description": "<what it does>", "version": "0.1.0" }
     ]
   }
   ```

6. Write `<name>/README.md`: what the plugin does, what it needs, the two install lines, and one first thing to try.
7. Put no `CLAUDE.md` at the plugin's root; it would not load. Standing instructions go in a skill.

## The check

The two programs this check runs are named, each with the line that runs it, in the compile root's section
`The programs`; below, `<release check>` and `<clean seat>` stand for those two lines.

1. Structure. Run `<release check> <name> --ledger <a ledger file kept beside the plugin, outside it>`: it refuses
   unequal versions in the two manifests, a payload changed at a version the ledger records, a `CLAUDE.md` at the
   root, a machine path in any file and a failing `claude plugin validate --strict`, each with its file and its fix.
   Fix every finding and run it again until it prints `PASSED`; when the version is released, run it once more with
   `--record`.
2. Loaded for one session. From an empty folder elsewhere, run `claude --plugin-dir /abs/path/<name>`. In that
   session: each skill is offered as `/<name>:<skill>`, each subagent is available, `/hooks` lists each hook, `/mcp`
   lists each server.
3. Each part does its job from the plugin: call one skill, trigger one hook, use one server tool.
4. Installed. Make the seat's root in a folder of your own — the system's temporary folder (`$TMPDIR`) serves —
   never inside a session's scratchpad (the folder `scratchpad` in a session's folder of Claude Code's own temporary
   folder, or any folder inside it) or inside a folder named `.artifact-work`: those are the two places Claude Code
   loads no folder's instructions, so check 5's `check` refuses a seat there. `<clean seat> new <that root>` prints a
   seat, refused when an instruction file or a `.mcp.json` sits in a folder above it; `<clean seat> install <seat>
   --marketplace /abs/path/<name>` installs it there signed out and prints a report whose every check is `true`: the
   marketplace added, each plugin installed and listed enabled at its manifest's version, its installed copy inside
   the seat, holding every skill and equal to the source folder file by file; a dependency installed from its
   repository is listed at that version with the commit it came from, and the report names its skill check under
   `unchecked`, since the seat holds no other copy of it to compare against.
5. Clean machine. `<clean seat> check <seat>` passes first, so a session in the seat is known to load a folder's own
   instructions. Then `<clean seat> run <seat> --prompt-file <a task asking the session to use one part> --out
   <transcript>.jsonl` starts a session whose only addition is the installed copy, with none of your settings and none
   of your tool servers; read the transcript to see the part do its job. Whatever fails there and not in check 3 is a
   dependency on your machine: go back to step 4. Then `<clean seat> remove <root> <seat>`.

## Its aids

- the plugin `plugin-dev`, where installed: its skill `plugin-structure` for the layout, its agent
  `plugin-validator` for check 1;
- `/reload-plugins` picks up an edit during check 2 without restarting.

## Below it

Nothing is beneath this node.
