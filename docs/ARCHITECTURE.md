# Architecture / 01

Bureau Replicate is a Python 3.10+ terminal harness, not a trained language model. The V4 implementation is dependency-free at runtime.

```mermaid
flowchart TD
  A[Prompt or scripted demo] --> B[Session and context assembly]
  B --> C[Provider adapter]
  C --> D{Tool requests?}
  D -->|No| E[Render final response]
  D -->|Yes| F[Validate schema and workspace paths]
  F --> G{Permission policy}
  G -->|Approved| H[Execute tool]
  G -->|Denied| I[Return refusal]
  H --> B
  I --> B
```

## Layers

| Layer | Responsibility |
| --- | --- |
| Provider adapter | OpenAI-compatible and native Anthropic messages; optional OpenAI-style SSE |
| Context | Built-in instructions, explicit global/project notes, sessions, custom prompts |
| Tool registry | List, read, search, exact replace, write, Git, plan, remember, Bash |
| Permission gate | Enforce read-only, ask, edits, full; plan mode overrides |
| State | Local JSON configuration and sessions; checkpoints for direct writes |
| Interface | curses TUI, event queues, onboarding, command palette, activity indicators |
| Demo | Isolated scripted engine; no real model or workspace actions |

## Trust boundary

The model proposes actions. Python performs them. A tool's text response is data, not authorization. Direct file tools constrain project paths; the shell runs with ordinary account privileges and is not sandboxed.

## Scope

No embeddings, model training, native Anthropic streaming or OS-level sandbox in V4. This is an educational implementation, not a replacement for a production security boundary.
