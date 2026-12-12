# Changelog

## 5.2.0 / AUTOPILOT
- Demo starts automatically with one of five projects, auto-typed prompts, timed builds, feature improvements and repair/polish passes.
- Virtual in-memory files and realistic simulated test streams; no model calls or shell execution.
- F8 replay, manual mode and normal/fast/instant playback.
- Seven new tests; 60 local tests passed.

## 5.1.0 / NEXUS · ReAct Loop
- Explicit Reason → Act → Observe → Decide state machine, visible stage trace, bounded loop/finish/halt decisions.
- One actual action per model turn; batched tool requests deferred until observations are returned.
- Linux/macOS Bash and native Windows PowerShell one-line installers, user-local upgrade, README expandable OS blocks and a standalone interactive installer page.
- Native Windows plain terminal fallback and PowerShell tool support; Codex bridge requires WSL on Windows.
- 53 local tests passed. macOS/Windows runtime and live account inference not verified.

## 5.0.0 / NEXUS
- Added custom ReActCycle validation, repeated denial protection and observation-based stall detection to the existing agent loop.
- Added experimental ChatGPT subscription-backed decision provider through the official Codex CLI, structured output and native account authentication checks.
- Added official Claude Code, Grok Build and full Codex native-session launch options, requiring explicit confirmation.
- Added Subscription accounts onboarding, /accounts, /native NAME, --accounts, --native and --provider.
- Preserved V4 API/local providers, animated TUI, memory, prompts, sessions, permissions and offline demo.
- Added 12 automated tests; all 48 passed locally. Live subscription inference is not yet verified.

## 4.0.0 / PULSE
- Animated two-step onboarding and first-run selector.
- Offline scripted build, debug and review missions.
- Four permission levels, explicit full-access confirmation.
- F7 permission selector, F8 mission/workflow launcher, mouse support and reduced motion.
- Original local automated suite: 36 passing tests.

## 3.0.0 / Mission Control
- Command palette, themes, context attachments, recipes, telemetry.
- Planning mode, persistent direct-edit checkpoints, optional OpenAI-compatible streaming.
- Original suite: 24 passing tests.

## 2.0.0
- Full-screen TUI, named provider profiles, saved sessions.
- Global and project memory and system prompts.
- Planner, Git tools and undo.
- Original suite: 14 passing tests.

## 0.1.0 / V1
- Initial model/tool/result loop, provider connections, filesystem and shell tools.
- Original suite: 5 passing tests.

The original archive test results are separate from GitHub CI. Live providers remain unverified.
