# ReAct engine / NEXUS 05

ReAct means reasoning and acting, as described by [Yao et al. (ICLR 2023)](https://arxiv.org/abs/2210.03629). It is an agent pattern, not a model or a requirement to use LangChain. Bureau's implementation is a lightweight custom Python module, react_engine.py, wired into the existing agent loop.

```mermaid
flowchart TD
  U[User task + approved context] --> D[Decide next action or final answer]
  D -->|final| F[Answer]
  D -->|action| V[ReAct schema and repetition checks]
  V --> P[Workspace permission and path checks]
  P -->|allowed| T[Run Bureau tool]
  P -->|denied| O[Observation]
  V -->|rejected| O
  T --> O
  O --> S{Stalled, cancelled or step limit?}
  S -->|yes| F
  S -->|no| D
```

**Decide:** the model sees the task, system instructions, memory, available tool schemas and prior observations. Native API adapters use the provider's tool-call representation. The Codex adapter asks for a structured action or final answer from the official CLI.

**Act:** registered tool name, exact argument schema, string values, size and active allowed-tool set are validated. Bureau's existing permission gate and workspace protections still apply. The model cannot invoke the native-session launcher as a tool.

**Observe:** actual tool results are returned to the next model request in its provider-specific representation. Only concise public action summaries and tool results are shown; no claim is made to expose hidden chain-of-thought.

**Adapt:** an identical denied action is not executed again within the same user task. After two executions with the same arguments and identical observation, a further identical action stops the cycle. Explicit cancellation and the maximum model-request budget still apply. A new user prompt starts a new ReAct cycle.

The scripted demo exercises the same UI stages, but does not execute real tools or send requests to a model. Native Claude, Grok and full Codex handoffs use their own harness and are outside the Bureau ReAct loop.

## Verification

The 12 V5 tests include schema validation, final-answer handling, read-only restrictions, repeated denial, stalled action handling, API-key environment filtering, native-launch isolation, profile integration, authentication failure, and a subprocess-based mock Codex end-to-end loop. All 48 tests (including 36 V1–V4 tests) passed locally. The mock CLI is not a live subscription test.
