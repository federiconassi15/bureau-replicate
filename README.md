<div align="center">

<img src="assets/pulse.svg" alt="Bureau PULSE — a terminal-native coding agent" width="100%">

[![Version](https://img.shields.io/badge/build-4.0.0-79B8FF?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/Python-3.10%2B-79B8FF?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Linux-Arch%20%2F%20Omarchy-1793D1?style=flat-square&logo=archlinux)](docs/QUICKSTART.md)
[![Project](https://img.shields.io/badge/TKS-Replicate-AC93FF?style=flat-square)](docs/REPLICATE.md)

**A coding agent, not a language model.**

Local or cloud intelligence. Terminal-native interaction. Explicit control.

[Read the story](docs/REPLICATE.md) · [Architecture](docs/ARCHITECTURE.md) · [Quickstart](docs/QUICKSTART.md) · [Browser simulation](demo/index.html)

</div>

---

## 01 / What is Bureau?

Bureau Replicate is an educational Claude Code-inspired coding agent built for The Knowledge Society (TKS). It is separate from the larger Bureau platform. The project uses the model/tool/result loop described in the Decoding AI coding-agent course and the CodeCrafters challenge as its architectural reference, then adds its own interface, persistent context and permission system.

| Intelligence | Workspace | Interface |
| --- | --- | --- |
| Local endpoints or API keys | Search, read, edit and run tools | Animated curses TUI |
| Native tool calling | Diff previews and checkpoints | Command palette and onboarding |
| Named model profiles | Explicit project/global memory | Scripted offline demo |

## 02 / Try it

The [browser simulation](demo/index.html) is a standalone educational preview. Download the HTML file and open it locally in your browser; it uses scripted responses and never runs shell commands.

The actual V4 Python application and standalone Arch installer are distributed in the V4 archive. **Repository source import is pending until the original archive is uploaded**; see [publishing instructions](docs/PUBLISH.md). Do not confuse the browser simulation or the small teaching example with the full application.

Once the source is present, clone the repo and follow [Quickstart](docs/QUICKSTART.md). No API key is necessary for the application's scripted demo.

## 03 / How it works

```mermaid
flowchart LR
    U[User] --> H[Bureau harness]
    H --> M[Local or cloud model]
    M --> G{Tool call?}
    G -->|Yes| P{Permission gate}
    P -->|Allowed| T[Workspace tool]
    P -->|Denied| R[Denied result]
    T --> H
    R --> H
    G -->|No| F[Final response]
    S[(Memory and sessions)] <--> H
```

The model proposes an action; Bureau validates and executes it. The result is returned to the model until the task finishes or the step budget is reached.

## 04 / Four generations

| Version | Focus |
| --- | --- |
| V1 | Agent loop, provider adapters, file tools |
| V2 | TUI, persistent sessions, memory, custom system prompts |
| V3 / Mission Control | Command palette, streaming, planning mode, checkpoints |
| V4 / PULSE | Animated onboarding, scripted missions, four permission levels |

The original local V4 archive passed 36 automated tests in a fresh test run. Live provider inference on target hardware remains to be verified. This repository does not claim a passing CI build until the source is imported and CI runs.

## 05 / Documentation

- [Replicate article](docs/REPLICATE.md) — motivation, tutorial and development process.
- [Architecture](docs/ARCHITECTURE.md) — how the harness operates.
- [Quickstart](docs/QUICKSTART.md) — installation, model setup and controls.
- [Security](SECURITY.md) — permissions and trust boundaries.
- [Roadmap](ROADMAP.md) — what remains.
- [Changelog](CHANGELOG.md) — four development iterations.

## 06 / Credits

Architectural references: [Build Your Own X](https://github.com/codecrafters-io/build-your-own-x), [Building a Coding Agent From Scratch — Decoding AI](https://github.com/decodingai-magazine/building-a-coding-agent-from-scratch-course), and [CodeCrafters' Build Your Own Claude Code challenge](https://github.com/codecrafters-io/build-your-own-claude-code).

Project direction and feature decisions by Federico Nassi; substantial implementation, automated testing and documentation assistance from ChatGPT. This is an independent educational project, not affiliated with Anthropic or the tutorial authors.

**Safety:** Full access is not a sandbox. Only run trusted prompts in trusted workspaces, preferably with standard permissions. Demo results are simulations, not real test results.
