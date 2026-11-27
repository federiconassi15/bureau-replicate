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
