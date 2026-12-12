# Account connections / NEXUS 05

Bureau supports different connection types; they are not interchangeable. No subscription token is extracted from a browser, copied out of a credential file or sent to Bureau.

| Connection | Billing | Agent harness | Status |
| --- | --- | --- | --- |
| ChatGPT account via official Codex CLI | Eligible ChatGPT/Codex plan and limits | Bureau ReAct with Codex structured decision backend | Experimental; mock CLI tested |
| Claude Code native | Official client's own selected Claude account or API billing | Anthropic's native CLI | Native launch; live login not verified |
| Grok Build native | Official client's eligible plan or other selected billing | Grok Build's native CLI | Native launch; live login not verified |
| Local models | Local server | Bureau ReAct | V4 connections preserved |
| API keys | Provider API billing | Bureau ReAct | V4 connections preserved |

## ChatGPT: use your subscription within Bureau

Install/update Codex from the [official instructions](https://learn.chatgpt.com/docs/cli/reference), then sign in:

```bash
codex login
codex login status
bureau-replicate --setup --provider chatgpt
bureau-replicate
```

Choose ChatGPT in the official login. The login-status command must report ChatGPT authentication. Use default for the official CLI's default model or enter a model ID your Codex account supports. Bureau does not know your plan balance or model entitlement. /model ID switches the current selection; /profile NAME switches saved provider profiles.

Bureau invokes codex exec once per decision using the official structured-output flags, an ephemeral session, a private temporary working directory, read-only sandbox, and no automatic escalation. It omits inherited API-key variables and ignores user config to avoid inheriting integrations. Codex still manages authentication and its own sandbox, so this is not a guarantee of filesystem confidentiality or complete isolation. Treat the CLI and its installation as trusted. Bureau sends its assembled system instructions, memory, conversation and tool observations to Codex; do not include sensitive content without authorization. No automatic API-key fallback. One Bureau task may consume multiple Codex turns and feel slower than native Codex; live inference has not been tested in the development environment.

## Claude: native subscription session

Install Claude Code from [Anthropic's official setup guide](https://code.claude.com/docs/en/setup). Run claude and sign in through its own flow. Then open it from Bureau:

```bash
bureau-replicate --native claude
```

Or use /native claude in the TUI. Anthropic permits end users to sign into their own unmodified CLI; third-party subscription-token routing and third-party Claude.ai login are restricted. See [legal and compliance](https://code.claude.com/docs/en/legal-and-compliance). This is a separate native session, not a Claude subscription inference adapter for Bureau's ReAct loop. Native tools, approvals, session history and billing are controlled by Claude Code. Check its selected authentication method, especially if you also have API keys configured.

## Grok: native subscription session

Install the current official [Grok Build CLI](https://docs.grok.com/build/overview). Run grok login, choose your account, and check eligibility. Then:

```bash
bureau-replicate --native grok
```

Or use /native grok. Availability depends on your actual subscription; a Grok subscription is not a general xAI API credit. Like Claude, this opens the official native agent, not a Bureau inference adapter. For direct ReAct integration use the existing xai API-key provider.

## Account center and safety

--accounts or /accounts shows installed native clients, not verified account entitlements. In the onboarding wizard choose Subscription accounts. /native codex opens full native Codex as an alternative to the structured bridge. Native sessions require explicit OPEN confirmation and are disabled in demo, plan, chat-only and read-only mode. They receive the current workspace directory only, not Bureau memory or conversation. Bureau cannot enforce their internal permissions or undo their edits; review native approvals before running commands. Never paste passwords or authentication tokens into Bureau prompts.

## References

- [Codex with a ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
- [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)
- [Claude Code credential use](https://code.claude.com/docs/en/legal-and-compliance)
- [Grok Build CLI](https://docs.grok.com/build/overview)

## Platform note (V5.1)

Linux/macOS and Windows via WSL can use the experimental Codex ReAct bridge. Native Windows can use HTTP API/local models and launch official native clients if installed, but the Codex decision bridge is deliberately disabled there pending validation. macOS and Windows hosts have not been tested.
