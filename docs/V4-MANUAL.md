# BUREAU // REPLICATE 4.0.0 — PULSE

An independent, educational Claude Code-style coding agent for TKS. Not the existing Bureau platform. Python 3.10+ and Linux; no third-party runtime Python packages. Git is optional for Git tools. A terminal with curses support is needed for the TUI.

## What's new in V4

- Animated full-screen two-step onboarding: select an offline demo, local model, or cloud API, then choose permissions. Local/cloud configuration continues with a provider selector and secure key prompt. Run `bureau-replicate --onboard` again at any time. First interactive launch without configuration opens it automatically.
- PULSE interface: moving activity rail, status animation, animated scripted responses, mouse selection in the command palette and mouse-wheel scrolling where supported. F7 opens the permission menu; F8 opens the demo mission or real workflow menu. `/animation off` or `--no-animation` reduces motion.
- Offline demo: build, debug and review scenarios. Every response and tool result is scripted and labeled. No model calls, actual shell commands, or real project edits; demo commands use temporary local state that is deleted when the process exits normally. Real provider switching and imports are disabled in demo mode. Demo test results are fictional, not verification of actual code. Use `--demo --permissions full` for a no-prompt scripted demonstration.

### Permissions

| Level | Direct project edits | Shell commands |
|---|---|---|
| read-only | Blocked | Blocked |
| ask (default) | Ask | Ask |
| edits | Auto-approve | Ask |
| full | Auto-approve | Auto-approve |

Full requires explicit approval in onboarding, the F7 menu, or by typing FULL at startup when using `--permissions full` with a real provider. Full resets on restart; permissions are not stored. No sudo is granted. Shell commands run with your ordinary user privileges and can affect files outside the project, access the network and read data. This is not an OS sandbox. Direct file tools remain workspace-scoped and block common secret paths; this does not make shell commands safe. Memory proposals and context attachments still require separate approval. Plan mode overrides permissions and blocks agent edits and shell. User-issued memory/settings commands remain available even in read-only mode. Git read operations may ask. Do not use full access on untrusted projects or prompts.

### Quick demo

```bash
bureau-replicate --demo
# Press F8 and pick a scenario, or type: Build a tiny CLI
# F7 opens permissions; Ctrl+P opens all commands
```

36 automated tests passed, including the inherited 24. Terminal smoke test covered onboarding, F7 palette and simulated approval flow. Live providers have not been tested against actual API accounts or local model installations. Curses animations depend on terminal support.

## Install / upgrade on Arch or Omarchy

```bash
bash install-bureau-v4.sh
bureau-replicate --onboard
bureau-replicate
```

If Python is missing, run `sudo pacman -S --needed python`. If the short command is not found, use `~/.local/bin/bureau-replicate` or add that directory to PATH. The installer installs into your user account, preserves v1 config, backs up the previous program, and leaves unrelated `bureau` commands alone. It refuses to overwrite unrelated launchers. No root required. V4 uses the same isolated Replicate install and configuration locations; unrelated Bureau installations are left untouched.

## Quick start

- `bureau-replicate --demo` — explicitly scripted offline demo, not actual model inference.
- `bureau-replicate --setup` — configure your default endpoint and model. Use an exact model ID supported by the provider.
- `bureau-replicate --setup --profile local` — configure a named connection; e.g. Ollama at `http://127.0.0.1:11434/v1` (server must already be running). Choose a model that supports native tool calling. `--profile local` starts with that profile.
- `bureau-replicate --models` or `/models` — list model IDs if the endpoint supports it.
- `bureau-replicate --resume` — resume most recent saved session for the working directory.
- `bureau-replicate --plain` — traditional CLI instead of full-screen TUI.
- `bureau-replicate --chat-only` — no coding tools, useful for models that lack tool calling.
- `bureau-replicate --root /path/to/project` — set workspace.

Ollama, LM Studio, llama.cpp and custom OpenAI-compatible servers are supported connection types, as are OpenAI, Anthropic (native Messages API), Gemini (OpenAI-compatible endpoint), xAI, Groq and OpenRouter. Provider/model compatibility varies. The program does not install or download models. Existing config from v1 is reused. Named profiles have independent endpoints and credentials.

## TUI

Full-screen curses UI with scrollable messages, color-coded tool events, animated working indicator, command history, keyboard editing, a project/model/plan sidebar on wide terminals, and scrollable approval dialogs. Enter sends, Page Up/Down scrolls, F1 help, F2 sessions, F3 memory, F4 system instructions, F5 remote model list. Ctrl+C requests cancellation or exits when idle; in-flight HTTP requests and shell commands can take time to finish. `/exit` exits when idle. Optional OpenAI-compatible SSE streaming is available via `--stream` or `/stream on`; native Anthropic responses remain non-streamed.

## Memory and system prompts

```
/remember Prefer Python and pytest in this project.
/remember-global Keep explanations concise.
/memory
/forget NOTE_ID
/forget-global NOTE_ID
/system You are a senior Python engineer. Test every change.
/system-global Explain tradeoffs directly.
/system-file AGENTS.md
/system-show
/system-reset
/system-global-reset
```

Project memory and system instructions are isolated by the canonical workspace path. Global notes are included across all projects. The model can propose durable project notes only with explicit approval. No embeddings or automatic memory summarizer; notes are supplied in subsequent system prompts (bounded to 16,000 characters per scope). Forgetting a note does not erase previously saved conversations or data already sent to a provider. Prompts are bounded to 12,000 characters per scope. Built-in safety/workspace instructions are always included. Only explicitly loaded prompt files become system instructions.

## Sessions and tools

`/new`, `/sessions`, `/resume ID`, `/status`, `/profile NAME`, `/profiles`, `/model MODEL_ID`, `/mode chat`, `/mode agent`, `/undo`. Model switches retain transcript but reset model conversation context. Old turns are trimmed when serialized context grows beyond the rough character budget; this is not a precise token counter. Session files persist on disk; avoid running two instances against the same session. Undo checkpoints for direct agent writes are saved with each session in local state, including previous file contents. Restore the session to undo after a restart; arbitrary shell changes are not tracked. It refuses to undo files that changed since the agent edit.

Tools: list files, read files, read numbered lines, literal search, glob filenames, write file, exact replacement, Git status, Git diff, plan, remember and Bash. File changes show a diff; Bash and Git output inspection request approval. The agent loop passes tool results back to the model and continues up to a bounded step limit. The tool interfaces validate project-relative paths and exclude common credential paths. Shell commands are **not sandboxed**, can access your account's files/network and can have irreversible effects; review every command. Git output and model-selected project content may be sent to the provider. API keys are saved locally in permission-restricted but unencrypted configuration if typed during setup; leaving the key blank uses the provider environment variable. Memory and transcripts are also local, permission-restricted, unencrypted, and can contain sensitive code or output. Do not save secrets in prompts or memory. Use a trusted project and endpoint. HTTP API keys are only allowed over loopback; redirects are refused. Not production-hardened.

## Architecture / TKS learning notes

1. HTTP model client and provider adapters: construct API messages and parse native tool calls.
2. Tool schema registry: expose available functions as JSON schemas.
3. Workspace executor: validate paths, inspect files, preview edits, request permissions, run commands.
4. Agent loop: user message → model → tool calls → results → model until answer/step limit.
5. State layer: JSON sessions, explicit memory, user system instructions, named provider profiles.
6. Interface: curses UI and background worker, event queues and interactive approvals.

Built on the v1 and v2 Replicate implementations, inspired by the Build Your Own X coding-agent course (https://github.com/itsdecodingai/building-a-coding-agent-from-scratch-course) and CodeCrafters challenge (https://github.com/codecrafters-io/build-your-own-claude-code). Original educational implementation with AI assistance, not a clone of Anthropic's source code. For TKS, disclose assistance, read the code, and demonstrate your understanding. Example prompt using a real model: 'Create a Python CLI calculator, write tests, run them and fix failures.'

## Verification

`python -m unittest -v` runs 24 tests (v1–v3); simulated HTTP tests cover OpenAI and Anthropic tool loops. Local pseudo-terminal testing covers TUI interaction. Live API and hardware-specific behavior must still be verified on your machine.

## V3: Mission Control

- Ctrl+P: searchable command palette. Up/down selects, Enter runs a command or inserts it into the composer for an argument, Esc closes. F6 toggles the dashboard. Wide terminals show the model, session mission, activity, provider-reported tokens, checkpoints, plan and workspace. Four project-persistent themes (`/theme cobalt`, `ember`, `matrix`, `violet`) use 256-color terminals; basic terminals fall back to standard colors.
- `/mode plan` limits model tools to read-only inspection and task planning. Shell, writes and durable memory creation by the model are blocked by the executor; Git inspection still requires approval. `/mode agent` enables normal approval-gated tools. `/mode chat` disables model tool calls. These modes do not restrict explicit user commands such as `/undo`.
- `/recipe ship TASK`, `/recipe debug TASK`, `/recipe review`, `/recipe learn TASK` send reusable workflow prompts to the active model. They are instructions, not separate autonomous agents.
- `/attach PATH` previews and approves a snapshot of a workspace text file for the next model prompt. `/attachments` lists pending snapshots; `/detach` clears. Snapshots are bounded and cleared when sent or switching sessions. Approved snapshots may be stored in model history and transmitted to the selected provider.
- `/memory-find TEXT` searches explicit memory; `/title TEXT` names the current session; `/export` writes its transcript to a permission-restricted Markdown file under local state. `/tree [PATH]` shows a bounded workspace file outline; `/stats` shows session telemetry. Reported token counts are cumulative only where the endpoint supplies usage; zero may mean unavailable. No estimates of cost are made.
- `/stream on` or `--stream` enables SSE for compatible OpenAI-style endpoints, including fragmented tool-call parsing. Some endpoints lack streaming tools; switch off if incompatible. Incomplete streams do not execute tools. Streaming is opt-in and applies to the current model connection only. Native Anthropic streaming is not implemented.
- Ctrl+C cancels running shell process groups (a child that deliberately detaches may survive); the 60-second shell timeout remains. Blocking HTTP reads can still take up to their timeout. Live shell output appears in the TUI, capped for display. Shell commands are not a sandbox.
- Checkpoints persist in session JSON, capped at 30 direct file edits per session. They may contain sensitive prior file contents; session data is local and unencrypted. Undo rechecks file content before applying, but cannot undo shell operations and is not a general backup. Avoid concurrent sessions modifying the same project. 

### Quick demonstration

Run `bureau-replicate --demo`, press Ctrl+P, search for a theme, and choose it. Try `/title TKS demo`, `/remember Use pytest`, `/memory-find pytest`, `/mode plan`, `/tree` and `/stats`. The offline demo is explicitly scripted; a real configured model is necessary for autonomous coding. For a real model, select agent mode and run `/recipe ship Build a tiny calculator CLI with unit tests`. Review each tool approval, then inspect `/stats` and `/export`.

### Test coverage

24 unit/integration tests, including simulated OpenAI/Anthropic HTTP and SSE endpoints, permission checks, plan mode, cancellation, session persistence, undo, attachment snapshots, memory and themes. The command palette, theme selection, and memory were also exercised in a real pseudo-terminal. No live API keys or local model server were available in the build environment. 
