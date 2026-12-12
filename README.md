<div align="center">

<img src="assets/nexus.svg" alt="Bureau NEXUS — one workspace, your models, your accounts" width="100%">

[![Version](https://img.shields.io/badge/version-5.0.0-79B8FF?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-79B8FF?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Linux-Arch%20%2F%20Omarchy-1793D1?style=flat-square&logo=archlinux)](docs/QUICKSTART.md)
[![Project](https://img.shields.io/badge/TKS-Replicate-AC93FF?style=flat-square)](docs/REPLICATE.md)
[![Tests](https://img.shields.io/badge/local%20tests-48%20passed-2EA043?style=flat-square)](docs/REACT.md)

**One workspace. Your models. Your accounts.**

[Quickstart](docs/QUICKSTART.md) · [Account connections](docs/ACCOUNTS.md) · [ReAct engine](docs/REACT.md) · [Replicate article](docs/REPLICATE.md)

</div>

---

## 01 / NEXUS: accounts meet agents

Bureau Replicate is an independent Claude Code-inspired coding agent built for The Knowledge Society (TKS), separate from the larger Bureau platform. V5 preserves the animated V4 interface, persistent context and local/API providers, and adds a real ReAct orchestration module and account-aware connections.

| Connection | Billing | Agent engine |
| --- | --- | --- |
| ChatGPT account | Official Codex plan and limits | Bureau ReAct via structured Codex exec (experimental) |
| Claude subscription | Official client's selected account | Native Claude Code handoff |
| Grok subscription | Eligible official account | Native Grok Build handoff |
| OpenAI, Anthropic, xAI, Gemini, Groq, OpenRouter APIs | Separate API billing | Bureau ReAct |
| Ollama, LM Studio, llama.cpp | Local inference | Bureau ReAct |
| Offline demo | No model or billing | Explicitly scripted simulation |

Subscription sign-in stays in the official clients. Bureau does not collect subscription tokens. Native sessions use their own tools, permissions and history; the ChatGPT bridge is a different integration that returns structured action proposals to Bureau. Live subscription inference has not been verified. See [account connections](docs/ACCOUNTS.md).

## 02 / Install

```bash
git clone https://github.com/federiconassi15/bureau-replicate.git
cd bureau-replicate
bash install-bureau-v5.sh
bureau-replicate --onboard
```

The installer builds from the checked-out source and preserves Replicate data. It requires Python 3.10+ and does not overwrite unrelated Bureau launchers. For release assets, check the version listed on [Releases](https://github.com/federiconassi15/bureau-replicate/releases); V5 source on main is available even before V5 release assets are published.

```bash
# Official Codex CLI must already be installed
codex login
bureau-replicate --setup --provider chatgpt
bureau-replicate

# Native alternatives (install/sign in to each official client first)
bureau-replicate --native claude
bureau-replicate --native grok

# No account required
bureau-replicate --demo
```

Use Ctrl+P or /accounts in the TUI to explore account commands. The [browser simulation](demo/index.html) is a separate offline educational preview, not the actual agent.

## 03 / ReAct

```mermaid
flowchart LR
    U[Task + context] --> D[Decide]
    D -->|final| F[Answer]
    D -->|action| V[Validate]
    V --> P{Permission gate}
    P -->|allowed| T[Bureau tool]
    P -->|denied| O[Observation]
    V -->|rejected| O
    T --> O
    O -->|adapt| D
    O -->|stalled or limit| F
    S[(Memory and sessions)] <--> D
```

The custom ReAct module checks the available tool schema and read-only policy, prevents repeat execution of an identical denied action, detects repeated identical observations and maintains a bounded model-request loop. Native provider tool calls and the structured Codex bridge use the same validated Bureau execution path. Only public action summaries and actual observations are displayed.

## 04 / Five generations

| Version | Focus |
| --- | --- |
| V1 | Agent loop, model adapters, file tools |
| V2 | TUI, memory, system prompts, sessions |
| V3 / Mission Control | Streaming, plan mode, checkpoints, command palette |
| V4 / PULSE | Animated onboarding, offline missions, permission controls |
| **V5 / NEXUS** | **Account connections, Codex decision bridge, ReAct controller** |

## 05 / Verification and documentation

```bash
python3 -m unittest discover -v
python3 scripts/build_release.py
```

48 automated tests passed locally, including all 36 V1–V4 tests and 12 new tests. The Codex end-to-end test uses a mock executable; it is not evidence of live subscription usage.

- [Account connections](docs/ACCOUNTS.md)
- [ReAct engine](docs/REACT.md)
- [Quickstart](docs/QUICKSTART.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Original TKS Replicate article and V5 update](docs/REPLICATE.md)
- [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md)
- [Release publishing](docs/PUBLISH.md)

## 06 / Credits

Architectural references: [Build Your Own X](https://github.com/codecrafters-io/build-your-own-x), [Building a Coding Agent From Scratch — Decoding AI](https://github.com/itsdecodingai/building-a-coding-agent-from-scratch-course), [Build Your Own Claude Code — CodeCrafters](https://github.com/codecrafters-io/build-your-own-claude-code), and [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629).

Project direction and feature decisions by Federico Nassi; substantial implementation, automated testing and documentation assistance from ChatGPT. Not affiliated with the referenced vendors or tutorial authors.

**Safety:** Full access is unsandboxed. Native clients have their own permissions. The Codex bridge requests a read-only sandbox, but this is not a guarantee of filesystem confidentiality. Prefer standard permissions, trusted projects, and non-sensitive context. Demo output is fictional.
