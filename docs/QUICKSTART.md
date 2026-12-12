# Quickstart / NEXUS 05

## Install or upgrade from source

```bash
sudo pacman -S --needed python git
git clone https://github.com/federiconassi15/bureau-replicate.git
cd bureau-replicate
bash install-bureau-v5.sh
bureau-replicate --onboard
```

The installer preserves existing Replicate settings. Run as your normal user. Alternatively, download the V5 standalone installer when listed on [Releases](https://github.com/federiconassi15/bureau-replicate/releases), or generate it with python3 scripts/build_release.py.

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
