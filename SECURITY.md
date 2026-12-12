# Security

Bureau is an educational application, not a security sandbox.

- Use standard permissions for real projects.
- Full access can run commands without confirmation using your user privileges, including outside the project. It requires explicit approval and resets on restart.
- Direct file tools check workspace-relative paths, but arbitrary shell execution is not constrained by those checks.
- API credentials, memory and transcripts are stored locally with restricted permissions, not encrypted.
- A cloud provider receives the context submitted to it, which may include source files and command output.
- Do not store secrets in memory, system prompts or project files shared with a model.
- Scripted demo output is fictional and never executes real tools.
- Report vulnerabilities privately to the maintainer rather than posting credentials or exploit details in a public issue.

## V5 account connections

Bureau does not read or store consumer subscription tokens. The Codex bridge invokes the official client with a read-only sandbox, temporary cwd, ephemeral mode and filtered environment. No API-key fallback. This does not guarantee filesystem confidentiality or prevent every native-client integration. Bureau sends selected conversation context and observations to Codex; treat that context as cloud-bound. Native handoff requires explicit confirmation and runs with the native client's own security settings. Its actions are not covered by Bureau's approvals or undo. Bureau cannot verify plan entitlements merely from installed executables.

The ReAct loop validates action arguments, refuses repeated identical denied actions and stops repeated identical observations. These controls complement, not replace, OS-level isolation.

## V5.1 cross-platform installers

Inspect the scripts before executing commands from the network. The bootstraps clone current main, run the user-local installer, preserve memory and configuration, and refuse unrelated launchers and symlinked app directories. Windows uses a process-only PowerShell execution policy override for the downloaded bootstrap, not a persistent policy change. Windows shell cancellation may leave descendant processes; do not treat it as isolation. Use standard permissions, and WSL for the experimental Codex decision bridge.
