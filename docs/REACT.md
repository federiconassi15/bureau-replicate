# ReAct / NEXUS 5.1

The implementation follows the exact four stages in the TKS Demo Day booth script: **Reason → Act (Tool) → Observe → Decide**. ReAct is a reasoning-and-acting pattern, not a separate LLM. See [the original ReAct paper](https://arxiv.org/abs/2210.03629).

```mermaid
flowchart TD
    R["01 · REASON: assess goal and available evidence"] --> A["02 · ACT: validate and request one real tool"]
    A --> O["03 · OBSERVE: receive actual output, errors or denial"]
    O --> D{"04 · DECIDE: is more work needed?"}
    D -->|Not done: feedback to model| R
    D -->|Final answer| F["Finish with evidence and limitations"]
    D -->|Budget / repeat / denial guard| H["Halt, not success"]
    R -->|No tool needed| F
```

## Actual runtime

- **Reason:** The agent sends the user goal, memory, system prompts, available tools and previous observations to the model. The trace exposes public stage descriptions, not private chain-of-thought.
- **Act:** A model-proposed action is validated against the registered tool and argument schema, then checked by the existing workspace permission gate. Only one action is executed per model turn. Extra batched calls receive a deferred result so tool-call protocols remain valid and the model must request them again after observing the first result.
- **Observe:** The tool result (including errors, permission denials and command exit codes) is stored in the conversation, shown to the user, and returned to the next model request.
- **Decide:** The controller emits a loop/stop event. On the next reasoning request the model assesses the previous observation and chooses another action or a final response. A final response does not itself prove the task succeeded. Step-budget exhaustion or repeated actions stop the loop without declaring success.

The ReActCycle state machine enforces legal phase transitions, counts iterations, and prevents continuation after a terminal decision. Repeated denied actions and repeated identical observations are blocked. API-key/local models and the experimental Codex decision bridge use this path. Native CLI handoffs retain their own agent engines. Offline demo uses scripted observations and never runs real tools.

## Permissions and memory

Four permission levels remain: read-only, ask, edits, full. Standard mode allows normal file reads and prompts before edits and shell execution; some Git actions also prompt. The context harness retains approved project/global memory, sessions and system instructions. This complements the model's context window rather than modifying its weights.

## Verification

53 local automated tests passed (48 prior plus 5 new). The new tests exercise phase order, iteration budget, one-action deferral and feedback, denied-action observations and scripted-demo labeling. Live subscription inference remains unverified.
