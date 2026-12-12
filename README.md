<div align="center">

<img src="assets/nexus.svg" alt="Bureau NEXUS — one workspace, your models, your accounts" width="100%">

[![Version](https://img.shields.io/badge/version-5.2.0-79B8FF?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-79B8FF?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Linux-Arch%20%2F%20Omarchy-1793D1?style=flat-square&logo=archlinux)](docs/QUICKSTART.md)
[![Project](https://img.shields.io/badge/TKS-Replicate-AC93FF?style=flat-square)](docs/REPLICATE.md)
[![Tests](https://img.shields.io/badge/local%20tests-60%20passed-2EA043?style=flat-square)](docs/REACT.md)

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

## 02 / Install · choose your OS

<div align="center">

**ONE COMMAND. THREE PLATFORMS.**

[![Interactive installer](https://img.shields.io/badge/INSTALLER-OPEN%20OS%20SELECTOR-79B8FF?style=for-the-badge)](https://federiconassi15.github.io/bureau-replicate/)

</div>

Expand your operating system and use GitHub's built-in copy icon on its command block. The interactive page provides actual OS tabs and clipboard copying when GitHub Pages is enabled; see [installer guide](docs/INSTALL.md). GitHub README files do not execute custom JavaScript.

<details open>
<summary><strong>🐧 Linux</strong> · Terminal</summary>

Python 3.10+, Git, curl and Bash. Arch/Omarchy: sudo pacman -S --needed python git curl.

```bash
bash -c 'set -e; f=$(mktemp); trap "rm -f -- \"$f\"" EXIT; curl -fsSL https://raw.githubusercontent.com/federiconassi15/bureau-replicate/main/install.sh -o "$f"; bash "$f" linux'
```

</details>

<details>
<summary><strong>🍎 macOS</strong> · Terminal</summary>

Python 3.10+, Git, curl and Bash. With Homebrew: brew install python git.

```bash
bash -c 'set -e; f=$(mktemp); trap "rm -f -- \"$f\"" EXIT; curl -fsSL https://raw.githubusercontent.com/federiconassi15/bureau-replicate/main/install.sh -o "$f"; bash "$f" macos'
```

</details>

<details>
<summary><strong>⊞ Windows</strong> · PowerShell</summary>

Native PowerShell; Python 3.10+ and Git for Windows. Plain mode is supported; optional windows-curses enables the TUI. For the Codex bridge, use WSL and the Linux command.

```powershell
$p=Join-Path $env:TEMP ('bureau-'+[guid]::NewGuid()+'.ps1'); try { Invoke-WebRequest 'https://raw.githubusercontent.com/federiconassi15/bureau-replicate/main/install.ps1' -UseBasicParsing -OutFile $p; powershell.exe -NoProfile -ExecutionPolicy Bypass -File $p; if($LASTEXITCODE -ne 0){throw 'Install failed'} } finally { Remove-Item -LiteralPath $p -Force -ErrorAction SilentlyContinue }
```

</details>

Review the installer scripts before running a downloaded command: [Unix](install.sh) · [Windows](install.ps1) · [install core](scripts/install.py).

After installation:

```bash
bureau-replicate --onboard
bureau-replicate --demo
```

If the command is not found, reopen your terminal or add ~/.local/bin to PATH on Unix. The installer preserves existing Replicate state. Native Windows uses plain mode if curses is unavailable and has limited cancellation; use WSL for the Codex bridge. macOS and Windows support are experimental and have not yet been tested on those hosts.

```bash
codex login
bureau-replicate --setup --provider chatgpt
bureau-replicate
bureau-replicate --native claude
bureau-replicate --native grok
```

Use Ctrl+P or /accounts to explore provider commands. [Browser simulation](demo/index.html) is separate and scripted.

## Autopilot showcase / V5.2

`bureau-replicate --demo` starts immediately: a simulated user types a build request, asks for an improvement, then requests a fix and final polish. Watch timed Reason → Act → Observe → Decide cycles, virtual file diffs, auto-approved simulated permissions and streaming mock test logs.

| Project | Follow-up improvement |
| --- | --- |
| `orbit` | Task search, case and whitespace handling |
| `cirrus` | Offline weather, Fahrenheit conversion |
| `ledger` | Expense totals and category filters |
| `pixel` | Arcade movement and arena boundaries |
| `signal` | Service status and configurable latency threshold |

```bash
bureau-replicate --demo
bureau-replicate --demo --demo-project pixel
bureau-replicate --demo --demo-speed fast
bureau-replicate --demo --demo-manual
```

F8 picks a new project; Ctrl+C cancels. All prompts, model decisions, edits, approvals and test output are explicitly scripted; no real project files, AI accounts or commands are used. See [the Autopilot guide](docs/SHOWCASE.md).

## 03 / ReAct · the real loop

Based on the TKS Demo Day booth script: **Reason → Act (Tool) → Observe → Decide.**

```mermaid
flowchart LR
    R[01 Reason] --> A[02 Act / validate and authorize]
    A --> O[03 Observe actual tool outcome]
    O --> D{04 Decide}
    D -->|Not done: feedback| R
    D -->|Final response| F[Finish]
    D -->|Limit or stalled| H[Halt]
    R -->|No tool needed| F
```

One action per model turn, validated state transitions, real tool observations, explicit loop/finish/halt trace in the TUI, persistent memory/context and the existing four permission levels. No hidden chain-of-thought is displayed. Completion is not automatically equivalent to success. See [ReAct engine](docs/REACT.md).

## 04 / Five generations

| Version | Focus |
| --- | --- |
| V1 | Agent loop, model adapters, file tools |
| V2 | TUI, memory, system prompts, sessions |
| V3 / Mission Control | Streaming, plan mode, checkpoints, command palette |
| V4 / PULSE | Animated onboarding, offline missions, permission controls |
| V5 / NEXUS | Account connections, Codex decision bridge, ReAct controller |
| V5.1 / NEXUS | Explicit four-stage ReAct state machine, single-action feedback, cross-platform installation |
| **V5.2 / AUTOPILOT** | **Five self-running fictional projects, automated follow-ups and timed virtual builds** |

## 05 / Verification and documentation

```bash
python3 -m unittest discover -v
python3 scripts/build_release.py
```

60 automated tests passed locally, including seven new showcase tests. The Codex end-to-end test uses a mock executable; it is not evidence of live subscription usage.

- [Cross-platform installer](docs/INSTALL.md)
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
