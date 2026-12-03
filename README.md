<p align="center"><img src="assets/header.svg" alt="paia-base-kit" width="100%"></p>

# paia-base-kit

![Licence](https://img.shields.io/github/license/sancovp/paia-base-kit) ![Version](https://img.shields.io/github/v/tag/sancovp/paia-base-kit?sort=semver&label=version) ![Stars](https://img.shields.io/github/stars/sancovp/paia-base-kit?style=social) ![Last commit](https://img.shields.io/github/last-commit/sancovp/paia-base-kit)

A Claude Code plugin with two skills. `understand-something` tells your agent what a thing is: its definition, its
types, and the patterns it is used in. `compile-something` gives your agent the exact steps to make that thing, fitted
to the case at hand. Every Claude Code part is covered by both: the instruction file, skills, hooks, tool servers,
slash commands, subagents, plugins and teams, and the systems built by combining them.

## The problem it solves

Claude Code gives an agent parts to assemble, and an agent that does not know a part well either avoids it or builds
it badly. Knowledge about the parts is usually spread over many small skills with no order between them, so the agent
loads the wrong one, or loads a description when it needed steps. This package gives the agent two entries and one
rule: first load what the thing is, then load the steps to make it.

## Install

```
/plugin marketplace add sancovp/sancrev-marketplace
/plugin install paia-base-kit@sancrev-marketplace
```

## First use

Once installed, `claude plugin list` shows `paia-base-kit` enabled, and a new session's skills hold
`paia-base-kit:understand-something` and `paia-base-kit:compile-something`. Ask your agent to understand a part before
it builds one: "understand hooks, then compile a hook that blocks edits to the build folder." The agent opens the
understanding, then the method, and follows its steps.

## The skills it ships

<details>
<summary><b>compile-something</b></summary>

Returns the exact steps to make a thing, fitted to the case at hand — an instruction file, a skill, a hook, a tool server, a slash command, a subagent, a plugin, a team, or a whole system built from those Claude Code parts — and the steps to write a new understanding or a new compile method; it also carries the two programs that check a plugin before it is released, a release check of its folder and a clean seat to install and try it in. Use when about to build, change, package, check or release any Claude Code part. Pass the name of the thing to make.

</details>

<details>
<summary><b>understand-something</b></summary>

Returns what a thing is — its definition, its types and the patterns it is used in — for every Claude Code part (the instruction file, skills, hooks, tool servers, slash commands, subagents, plugins, teams), for the systems built from those parts, and for how understandings and compile methods are themselves written. Use before making, changing or choosing between Claude Code parts, and whenever asked what one is or how it works. Pass the name of the thing.

</details>

## How it works

Each skill takes the name of a thing. `understand-something hooks` opens the understanding of hooks: what a hook is,
the kinds of hook, and the patterns hooks are used in. `compile-something hook` opens the method for making a hook; its
first step is to open that same understanding, and its remaining steps use the choices the understanding led to. Both
skills are trees of plain files inside the plugin, opened one level at a time, so the agent reads only the branch it
needs. A thing you add yourself goes into a pair of skills of your own, named after you and shaped the same way; the
plugin's two skills say where yours are, so your agent looks there for anything the plugin does not hold.

## What it needs

Claude Code. The two programs a plugin's check runs need `python3`, nothing beyond its standard library.

## Roadmap

| version | what it holds | where it stands |
|---|---|---|
| **0.1.0** | the two skills; the understanding of every Claude Code part and of the systems built from them; a compile method for each part and for a whole system; the understanding of how understandings and methods are themselves written; your own pair of skills, made the first time you add a thing | reached |
| **0.1.1** | a method that sends your agent on to another method sends it to that method's own understanding first | reached |
| **0.1.2** | the plugin is published: its own public repository, and its line in the public install list | reached |
| **0.2.0** | every plugin's clean seat and release check: two programs the plugin method's check runs, so any plugin is installed signed out into a folder nothing of your machine reaches, tried there by a fresh session, and checked before it is released | reached |
| **0.2.1** | the clean seat keeps the tool servers of the plugin under test, and its own check proves it | reached |
| **0.2.2** | the clean seat checks a plugin installed from a repository — a dependency named by a version range among them — and says where a seat must not stand | reached |
| **0.2.3** | the clean seat names only the places measured to load no instructions, gives each plugin the plugins it depends on, keeps a project's own tool servers out unless asked to admit them, and never takes a listing it could not read for an empty one | reached |
| **0.2.4** | when two marketplaces have installed the same plugin, the clean seat refuses its bare name and asks you to name the copy you mean, as `name@marketplace` | reached |
| **0.2.5** | the plugin method tells you where to put a seat so its check passes, and the clean seat's own text names every file it refuses above a seat; the plugin pages say why a dependency named by a version range is listed by its HTTPS address; the release check's own tests pass on a machine without Claude Code | reached |

## Links

[Marketplace](https://github.com/sancovp/sancrev-marketplace)

## Changelog

Every publish is recorded in [CHANGELOG.md](./CHANGELOG.md).

## Licence

MIT License — see [LICENSE](./LICENSE).
