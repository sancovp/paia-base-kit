# tool-servers — MCP servers: tools backed by a running program

## What it is

A tool server is a program that speaks the Model Context Protocol (MCP) and offers Claude Code tools it did not have:
a database to query, a browser to drive, a service's API. Claude Code connects to it at the start of a session and its
tools appear beside the built-in ones, named `mcp__<server>__<tool>`.

Because it is a program that keeps running, a tool server can do what no other part can: keep state from one call to
the next, refuse a call that is out of order, and record what it was given as typed data. It gives no coordination
between servers and no enforcement outside its own tools: the model is free not to call it.

A server is declared by name with how to start it or where to reach it:

```json
{
  "mcpServers": {
    "local-tool": { "command": "npx", "args": ["-y", "some-mcp-server"], "env": { "API_KEY": "${API_KEY}" } },
    "remote-tool": { "type": "http", "url": "https://example.com/mcp", "headers": { "Authorization": "Bearer ${TOKEN}" } }
  }
}
```

## Its types

**By transport.**

| type | how Claude Code reaches it | declared with |
|---|---|---|
| `stdio` | starts it as a local process and talks over its stdin and stdout | `command` · `args` · `env` |
| `http` | sends requests to a URL | `type: "http"` · `url` · `headers` |
| `ws` | holds a WebSocket open | `type: "ws"` · `url` |
| `sse` | server-sent events; deprecated in favor of `http` | `type: "sse"` · `url` |

A `url` with no `type` is an error. `${VAR}` and `${VAR:-default}` are expanded from the environment in `command`,
`args`, `env`, `url` and `headers`, so a committed file carries no secret.

**By scope.** The scope decides who has the server.

| scope | where it is stored | who has it |
|---|---|---|
| local (the default) | `~/.claude.json`, under the project's path | one person, in one project |
| project | `.mcp.json` at the project's root, committed | everyone in the project, after each approves it |
| user | `~/.claude.json` | one person, in every project |
| plugin | the plugin's `.mcp.json` | wherever the plugin is enabled |

Where the same name is declared twice, local wins over project, project over user, user over a plugin's.

**By how it is built.** A server is written with an MCP library. In Python the usual choice is FastMCP, where a
function with a decorator becomes a tool, which fits simple and moderate servers; the lower-level MCP SDK gives control
of the whole protocol and lifecycle for servers with complex state, custom routing or middleware. Official SDKs exist
for TypeScript and other languages too.

**What a server offers besides tools.** Prompts, which appear as slash commands named `/mcp__<server>__<prompt>`, and
resources, which can be referenced by name.

**Limits and loading.** Tool search is on by default: a server's tools are deferred, listed by name only, and loaded
when the model searches for them, so many servers do not fill the context; `alwaysLoad: true` on a server exempts it.
`MCP_TIMEOUT` sets the startup timeout in milliseconds and `MAX_MCP_OUTPUT_TOKENS` the size of a result; a text result
over 50,000 characters is saved to a file.

**The commands around it.** `claude mcp add`, `add-json`, `list`, `get` and `remove` manage declarations from the
shell; `/mcp` in a session shows each server's status and handles sign-in.

## The ecosystem patterns

- **A tool server as a state machine.** The server holds the current step of a procedure and refuses a call that
  skips one. This is the one place a multi-step order can be enforced over many turns:

  ```python
  @mcp.tool()
  def next_step() -> dict:
      if not state.current_step_done:
          return {"error": "Complete the current step first"}
      state.advance()
      return state.instructions()
  ```

- **Typed capture.** A tool that takes typed arguments turns what the model did into records a program can route:
  without types the data is text to be read again, with them it flows to the next stage unattended.
- **Tool server or skill.** A skill plus a script reaches most one-shot capabilities at no standing cost. A tool
  server earns its place when state must persist between calls, when calls must be validated, or when the capability is
  a service already speaking MCP.
- **Tool server and hook.** An `mcp_tool` hook calls a server's tool on an event; a `PreToolUse` hook with a matcher
  such as `mcp__server__.*` guards a server's tools.
- **Tool server and subagent.** A subagent's `mcpServers:` field gives one worker a server the main session does not
  carry, connected only while that worker runs.

## Its sources

- https://code.claude.com/docs/en/mcp
- https://modelcontextprotocol.io — the protocol and its SDKs

## Below it

Nothing is beneath this node.
