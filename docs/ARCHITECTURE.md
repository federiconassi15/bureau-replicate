# Architecture / NEXUS 05

Python 3.10+, standard library core. See [ReAct engine](REACT.md) and [account connections](ACCOUNTS.md).

```mermaid
flowchart TD
  U[Animated TUI or CLI] --> C[Controller]
  C --> M[(Memory, prompts, sessions)]
  C --> R[ReActCycle]
  R --> A{Provider}
  A --> H[HTTP API / local model]
  A --> X[Official Codex exec structured backend]
  A --> D[Scripted offline demo]
  H --> V[Validate action]
  X --> V
  D --> V
  V --> P[Permission gate]
  P --> T[Workspace tools or simulated tool]
  T --> R
  C -->|explicit user-only handoff| N[Native Claude, Grok or Codex]
```

| File or subsystem | Responsibility |
| --- | --- |
| bureau.py | TUI, onboarding, providers, workspace tools, state, agent loop |
| react_engine.py | Action validation, denied/repeated action detection, Codex structured bridge, native handoffs |
| Store | Local global/project memory, system prompts and sessions |
| Workspace | Path checks, approvals, edits, checkpoints, shell execution |
| ScriptedAPI | No real inference, edits or shell execution |
| test_v5.py | Twelve additional integration and validation tests |

The ChatGPT bridge supplies decision JSON through official Codex exec; Bureau executes validated actions, not raw shell from model text. The official Codex subprocess uses a temporary cwd and read-only sandbox, with separate trust boundaries. Native handoffs are not model tools and do not receive Bureau history.

Read-only planning constrains Bureau tools but is not a general OS sandbox. Shell execution under full access is unsandboxed. Local state is unencrypted; API and subscription-backed model context is sent to the configured provider.

## V5.1 / Explicit state machine

The booth-script order is implemented as Reason → Act → Observe → Decide. The agent executes at most one action per model request and returns deferred results for additional tool calls. The next request receives the actual observation and decides whether to continue or finish. The TUI logs numbered stage transitions and halt reasons. See [ReAct](REACT.md).
