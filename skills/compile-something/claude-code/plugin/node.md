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

1. Structure. `claude plugin validate <name>` reports no error. Without that command: `python3 -m json.tool` passes on
   each JSON file, every skill is at `skills/<skill>/SKILL.md`, and nothing but the two JSON files is inside
   `.claude-plugin/`.
2. Loaded for one session. From an empty folder elsewhere, run `claude --plugin-dir /abs/path/<name>`. In that
   session: each skill is offered as `/<name>:<skill>`, each subagent is available, `/hooks` lists each hook, `/mcp`
   lists each server.
3. Each part does its job from the plugin: call one skill, trigger one hook, use one server tool.
4. Installed. `/plugin marketplace add /abs/path/<name>`, then `/plugin install <name>@<marketplace-name>`; start a new
   session and repeat check 2 without `--plugin-dir`.
5. Clean machine. Repeat check 4 where none of your own configuration exists (another user account, a container).
   Whatever fails there and not here is a dependency on your machine: go back to step 4.

## Its aids

- the plugin `plugin-dev`, where installed: its skill `plugin-structure` for the layout, its agent
  `plugin-validator` for check 1;
- `/reload-plugins` picks up an edit during check 2 without restarting.

## Below it

Nothing is beneath this node.
