# tool-server — build an MCP server and connect it, or connect an existing one

## First

Open the understanding `claude-code/tool-servers` with the skill `understand-something`, and read it whole.

## What to decide

- **Build or connect.** If a server for the capability already exists (a published package or a hosted URL), connect
  it: skip to step 6. Build one only for a capability of your own.
- **Whether a server is the right part.** If the capability is one stateless action, a skill with a script is
  cheaper (`compile-something claude-code/skill`, begun at its own `First`). Build a server when state must persist between calls, when calls must be
  validated, or when several tools share one resource.
- **Its tools.** List each tool: its name (a verb and a noun, `search_orders`), its typed arguments, what it returns,
  and what it refuses.
- **Its state.** What the server remembers between calls, and where that lives (in memory for one session, a file or
  a database across sessions).
- **Its library.** In Python: FastMCP for simple and moderate servers; the lower-level MCP SDK only where you need
  control of the protocol or lifecycle. In TypeScript: the official SDK.
- **Its transport.** `stdio` for a server run on the same machine as Claude Code; `http` for one reached over a
  network.
- **Its scope.** Just you in this project (local); everyone in the project (`.mcp.json`, committed); you everywhere
  (user); with a plugin (the plugin's `.mcp.json`).

## The steps

To build a server in Python with FastMCP, over `stdio`:

1. Make a folder for the server, and in it a virtual environment with the library: `python3 -m venv .venv` and
   `.venv/bin/pip install "mcp[cli]"`.
2. Write `server.py`. One decorated function per tool; the type hints and the docstring are what the model sees, so
   write the docstring as the tool's description: what it does, when to use it, what it returns.

   ```python
   from mcp.server.fastmcp import FastMCP

   mcp = FastMCP("orders")
   _orders: list[dict] = []          # the server's state: it lasts as long as the process

   @mcp.tool()
   def add_order(customer: str, item: str) -> dict:
       """Record one order for a customer and return it with its number."""
       if not customer.strip() or not item.strip():
           return {"error": "customer and item must both be non-empty text"}
       order = {"number": len(_orders) + 1, "customer": customer, "item": item}
       _orders.append(order)
       return order

   @mcp.tool()
   def search_orders(customer: str, limit: int = 10) -> list[dict]:
       """Return up to `limit` orders for a customer, newest first."""
       return [o for o in reversed(_orders) if o["customer"] == customer][:limit]

   if __name__ == "__main__":
       mcp.run()
   ```

   This file runs as written; replace its two tools and its state with your own.

3. Make each tool refuse bad input with a message that says what to pass instead. Return errors as values the model
   can read; never let a tool hang.
4. Write nothing to stdout except through the library: on `stdio`, stdout is the protocol. Send logs to stderr.
5. Test the server alone before connecting it. Start it by hand and confirm it stays up with no error, then call each
   tool's function directly in a short Python script with real arguments, including one bad input each.

To connect a server:

6. Add it at the scope decided, with absolute paths:
   - a local process: `claude mcp add --transport stdio --scope project orders -- /abs/path/.venv/bin/python /abs/path/server.py`
     (pass a secret with `--env KEY=value` before the name);
   - a hosted one: `claude mcp add --transport http --scope project orders https://example.com/mcp`
     (pass a header with `--header "Authorization: Bearer <token>"`).

   For project scope this writes `.mcp.json`. To write that file by hand instead, use the shape in the understanding,
   and write secrets as `${VAR}` so the committed file holds none.
7. For a plugin, put the same `mcpServers` object in the plugin's `.mcp.json` and write paths as
   `${CLAUDE_PLUGIN_ROOT}/…`.

## The check

1. `claude mcp list` shows the server as connected. `claude mcp get <name>` shows the command or URL you meant. A
   server that fails to connect: run its command by hand and read the error; the usual causes are a relative path, a
   missing dependency in the environment the command uses, or output on stdout.
2. In a new session run `/mcp`: the server is listed with its tools. A project-scope server asks for approval the
   first time.
3. Ask the agent for something only the server can do. It calls `mcp__<name>__<tool>` and uses the result.
4. Ask for something a tool must refuse. The agent receives your refusal message and corrects itself.
5. For state: make two calls where the second depends on the first, and confirm the second sees it.

## Its aids

- the skill `mcp-builder`, where installed, guides the design and evaluation of a server's tools;
- the skill `mcp-integration` of the plugin `plugin-dev`, where installed, covers declaring a server inside a plugin;
- the MCP Inspector (`npx @modelcontextprotocol/inspector <command>`) calls a server's tools by hand, for step 5.

## Below it

Nothing is beneath this node.
