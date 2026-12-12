# Quickstart / NEXUS 5.1

See the [OS selector and one-line installers](INSTALL.md). Linux and macOS use Bash; native Windows uses PowerShell. Python 3.10+ and Git are prerequisites. From a checked-out repository:

```bash
bash install.sh
bureau-replicate --onboard
bureau-replicate --demo
```

On Windows use PowerShell and run the checked-out install.ps1. Open a new terminal afterward. Native Windows defaults to plain mode if curses is not installed; use WSL for the Codex ReAct bridge. The macOS and Windows ports are experimental.

## Choose a connection

The animated wizard offers local models, cloud API keys, subscriptions or offline demo. Install and authenticate official native clients separately. See [accounts](ACCOUNTS.md).

```bash
bureau-replicate --demo
bureau-replicate --accounts
codex login
bureau-replicate --setup --provider chatgpt
bureau-replicate
bureau-replicate --native claude
bureau-replicate --native grok
```

For separate profiles: bureau-replicate --setup --profile local --provider ollama. Set the server endpoint and a tool-capable model ID. API-key plans are billed separately; local servers must already be running.

| Control | Action |
| --- | --- |
| Ctrl+P | Palette |
| F1–F6 | Help, sessions, memory, system prompts, models, sidebar |
| F7 | Permissions |
| F8 | Demo/workflows |
| /accounts | Installed clients and connection help |
| /native NAME | Launch official CLI; explicit confirmation |
| /mode plan | Read-only Bureau tool policy |
| /remember TEXT | Project memory |
| /system TEXT | Project instructions |
| /animation off | Reduce motion |

The official clients use their own permissions and do not share Bureau sessions or undo. Native handoff is unavailable in read-only, chat and demo modes. The offline demo is scripted. Live account inference remains unverified.

