# Install Bureau Replicate / NEXUS 5.1

Choose your OS below. The one-liners download a small bootstrap and run it after download. It clones current main and installs only the two runtime modules and a user-local launcher. Review [install.sh](../install.sh), [install.ps1](../install.ps1) and [scripts/install.py](../scripts/install.py) before running them. No administrator access is required by Bureau itself.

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

## Start

```bash
bureau-replicate --onboard
bureau-replicate --demo
```

On Linux/macOS, if the short command is not found, add ~/.local/bin to your shell PATH (or launch ~/.local/bin/bureau-replicate). On Windows reopen the terminal after installation. Native Windows uses PowerShell for the legacy bash tool and plain mode if curses is missing; optionally install windows-curses in the same Python environment. The Codex ReAct bridge is currently POSIX-only: use WSL on Windows. Native Windows timeout cancellation may not terminate descendant processes. Linux tests passed; macOS and native Windows have not been tested on physical hosts.

## Interactive selector

The static [installer page](../site/index.html) contains real OS tabs and a copy button. Download/open the HTML locally, or use the GitHub Pages workflow after selecting GitHub Actions as the repository's Pages source.
