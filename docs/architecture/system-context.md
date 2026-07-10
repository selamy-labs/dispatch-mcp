# Dispatch MCP system context

`dispatch-mcp` exposes a narrow MCP interface for dispatching work to an
allowlisted org-user/repository lane. The server owns validation, command
construction, and session-local status; the external lane runtime owns the
dispatched work and its durable state.

```mermaid
flowchart LR
    Client["MCP client"]
    Config[".repos.json<br/>allowlisted targets"]
    Server["dispatch-mcp<br/>FastMCP tools"]
    Dispatcher["Dispatcher<br/>validate, build argv, audit"]
    Records["In-memory records<br/>status and result"]
    Transport["SubprocessTransport<br/>shell=False"]
    Command["dotfiles-dispatch<br/>fixed command template"]
    Lane["Allowlisted org-user/repo<br/>lane runtime"]
    Identity["Runtime identity<br/>SSH key / GH_TOKEN"]

    Client -->|"stdio JSON-RPC"| Server
    Server --> Dispatcher
    Config --> Dispatcher
    Dispatcher --> Records
    Dispatcher -->|"fixed argv"| Transport
    Transport --> Command
    Command --> Lane
    Identity -. "resolved outside dispatch-mcp" .-> Lane
    Lane -->|"process outcome"| Dispatcher
    Dispatcher --> Server
    Server -->|"structured JSON"| Client
```

## Boundaries and invariants

- `dispatch_mcp.mcp_server` exposes `dispatch_unit`, `dispatch_status`,
  `dispatch_result`, and `dispatch_list` over stdio.
- `dispatch_mcp.core.Dispatcher` resolves each target against the configured
  allowlist before constructing the fixed `dotfiles-dispatch` argument vector.
- `dispatch_mcp.transport.SubprocessTransport` is the only production process
  boundary. It runs the argument vector with `shell=False` and carries no
  credentials.
- Audit and status records are in memory for the server process. Durable lane
  state remains outside this server in the lane runtime.
- Optional OpenTelemetry auto-instrumentation exports through OTLP without
  changing this dispatch path; stdout remains reserved for MCP JSON-RPC.
