# plugins — parts shipped together as one installable unit

## What it is

A plugin is a folder that packages Claude Code parts (skills, subagents, hooks, tool servers and more) so that another
person, project or machine gets all of them with one install. It is how a working setup stops being one person's
`.claude/` folder and becomes something versioned and shared.

```
my-plugin/
├── .claude-plugin/
│   ├── plugin.json        the manifest: who the plugin is
│   └── marketplace.json   a catalog, where this folder is also its own marketplace
├── skills/<name>/SKILL.md
├── commands/              flat command files (the older form)
├── agents/<name>.md
├── hooks/hooks.json
├── .mcp.json              tool servers
├── .lsp.json              language servers
├── monitors/monitors.json background commands that run for the whole session and report to it
├── output-styles/         output style files
├── workflows/             workflow scripts
├── themes/                theme files
├── bin/                   executables put on the Bash tool's PATH
└── README.md
```

Only the manifest and the marketplace file sit inside `.claude-plugin/`; every part sits at the plugin's root. A
`CLAUDE.md` at a plugin's root is not loaded.

A plugin gives bundling and distribution. It gives no runtime of its own: its parts work as independently as they
would alone, share no state because they came together, and are not made more enforceable by being packaged.

## Its types

**Standalone or plugin.** The same parts can sit in a `.claude/` folder or in a plugin.

| | standalone (`.claude/`) | plugin |
|---|---|---|
| a skill is called | `/hello` | `/my-plugin:hello` |
| fits | one person's or one project's own setup, quick experiments | sharing with a team or the public, versioned releases |

**The manifest, `plugin.json`.**

| field | what it is |
|---|---|
| `name` | required; kebab-case; the plugin's identifier and the namespace of its skills |
| `version` | users receive an update when it is raised; without it the commit is the version |
| `description` | shown where plugins are browsed |
| `author` | attribution: `name`, and optionally `email` and `url` |
| `displayName` · `license` · `keywords` | how it is shown and found |
| `userConfig` | values Claude Code asks the user for when the plugin is enabled, so nobody edits a settings file; one marked `sensitive` is kept in the machine's credential store |
| `dependencies` | plugins that must be enabled for this one to work |
| `defaultEnabled` · `engines` | whether it starts enabled, and which Claude Code versions it works on |
| `skills` · `commands` · `agents` · `hooks` · `mcpServers` · `lspServers` · `outputStyles` · `workflows` | where a part lives when it is not in its default folder |
| `experimental` | `monitors`, `themes` and `evals`, whose shape may still change |

The manifest is optional: a folder with parts in their default places loads without one, and a folder holding only a
`SKILL.md` at its root loads as a single skill.

**A monitor** is one entry of `monitors/monitors.json`: a `name`, a `command` run as a background process for the
session, a `description`, and optionally `when` (`always`, or `on-skill-invoke:<skill>` to start the first time that
skill runs). Monitors do not start in `-p` mode.

**The marketplace file.** A marketplace is a catalog of plugins: `.claude-plugin/marketplace.json`, holding a `name`,
an `owner` and a `plugins` array whose entries each have a `name` and a `source`. The source is `"./"` for the
marketplace's own folder, a relative path to a folder inside it, or an object naming a GitHub repository
(`{"source": "github", "repo": "owner/name"}`) or any git URL (`{"source": "url", "url": "…"}`). One marketplace can
list many plugins; a single-plugin repository is its own marketplace.

**A dependency.** `dependencies` names a plugin by its name alone, or by an object with a `name` and a `version` range
(`{"name": "<plugin>", "version": ">=0.2.0"}`). An install looks a dependency up in the marketplace the plugin was
installed from, so that marketplace lists it too; a session refuses to load a plugin whose dependency is not loaded
beside it (its start lists `{"plugin": "<name>@inline", "type": "dependency-unsatisfied", "message": …}` for a plugin
given by its folder), and a session given plugins by folder takes any copy given beside it as the dependency, whatever
marketplace that copy was installed from. A range installs only from tags named `<plugin name>--v<version>` in the dependency's repository, the highest one
the range admits, and an install with no such tag is refused ("has no git tag satisfying"). Claude Code reads those
tags with `git ls-remote` against the dependency's source: a `github` source over SSH unless the environment sets
`CLAUDE_CODE_PLUGIN_PREFER_HTTPS`, a `url` source at the address it names. Where no SSH key reaches GitHub, a `github`
source's tags cannot be read, and the install is refused with the same words, `has no git tag satisfying
>=<version>`, though the repository holds the `<plugin name>--v<version>` tags: the refusal names the version, and its
cause is the transport. The same repository named by a `url` source at its HTTPS address, or by the `github` source
with `CLAUDE_CODE_PLUGIN_PREFER_HTTPS` set, satisfies the range. So a dependency named by a version range is listed as a
`url` source at its HTTPS address, which installs for a person with no SSH key to GitHub and no setting. A plugin
installed
from a repository is listed by `claude plugin list` as its version with the commit it came from
(`<version>-<commit>`).

**By how it reaches a session.**

| way | what it does |
|---|---|
| `claude --plugin-dir <folder>` | loads the folder for one session without installing; repeatable; for development |
| `/plugin marketplace add <path or URL>` then `/plugin install <name>@<marketplace>` | installs it for good |
| `claude plugin marketplace add` · `claude plugin install` | the same, from the shell |

A folder loaded with `--plugin-dir` takes precedence over an installed plugin of the same name. `/reload-plugins`
picks up changes without a restart. `claude plugin validate <path>` checks a plugin's files.

**Paths inside a plugin.** `${CLAUDE_PLUGIN_ROOT}` is the folder the plugin is installed in, used in its hooks and
tool server declarations; `${CLAUDE_PLUGIN_DATA}` is a folder that survives updates.

## The ecosystem patterns

- **Build the parts, then package.** A plugin is a composition, never one thing built in one pass. Each part is made
  and tested by its own method, then the manifest is written around them.
- **A plugin whose parts lean on each other.** A skill that tells the model how, a hook that holds it to that, a
  subagent that checks the result, and a tool server that keeps the state: packaged together they arrive as one
  working system.
- **Private and public.** A plugin in a private repository is still a plugin; whether it is published is a separate
  decision from whether it is packaged. Offered to others, it goes through a marketplace of the author's own, or is
  submitted to the directory kept by Claude Code's maker, which is what people browse on claude.ai.
- **An install skill.** A plugin cannot run a program at install. A plugin that needs a setup step ships a skill
  whose instructions perform it, which the person calls once.
- **Testing in levels.** Structure and syntax; each part alone; the plugin loaded with `--plugin-dir`; then a clean
  machine. The official toolkit `plugin-dev` carries a validator agent for the first of these.

## Its sources

- https://code.claude.com/docs/en/plugins
- https://code.claude.com/docs/en/plugins-reference
- https://code.claude.com/docs/en/plugin-marketplaces
- https://code.claude.com/docs/en/plugins/publish

## Below it

Nothing is beneath this node.
