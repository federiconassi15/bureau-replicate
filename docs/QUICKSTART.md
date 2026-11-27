# Quickstart / 02

## Try the simulation now

Download [demo/index.html](../demo/index.html) and open it in your browser. All responses are scripted. No model or shell is involved.

## Real application

The separately packaged V4 source archive is ready; see the [publishing instructions](PUBLISH.md) for repository import and release creation. Once published, download the installer from [Releases](https://github.com/federiconassi15/bureau-replicate/releases).

On Arch / Omarchy:

```bash
sudo pacman -S --needed python git
bash install-bureau-v4.sh
bureau-replicate --onboard
```

Run as a regular user. The installer preserves Replicate configuration and refuses to overwrite unrelated launchers.

```bash
bureau-replicate --demo
bureau-replicate --setup
bureau-replicate --setup --profile local
bureau-replicate --profile local
```

For Ollama, start its server separately and configure http://127.0.0.1:11434/v1 with an installed tool-capable model. For cloud models use the relevant provider API key or environment variable. Never commit your credentials.

| Control | Action |
| --- | --- |
| Ctrl+P | Palette |
| F1 | Help |
| F2 | Sessions |
| F3 | Memory |
| F4 | System prompts |
| F5 | Model list |
| F6 | Sidebar |
| F7 | Permissions |
| F8 | Demo/workflows |

Use /animation off to reduce motion, /mode plan for read-only agent planning, and /remember for project notes. The scripted demo is not real inference.
