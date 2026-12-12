# I Built My Own Claude Code. But What Actually Makes It an Agent?

*By Federico Nassi · TKS Replicate*

Everyone and their mother seems to be using Claude Code or some other AI coding agent at this point, but how many people actually know what is happening when they give one a prompt?

In my Learn article, *What Do We Lose When Everything Becomes Easier to Have?*, I talked about the difference between someone who can describe an application to an AI and someone who understands how the application works. So for my Replicate, I wanted to go one layer deeper. Instead of using an AI coding agent to make another random application, what if the application I was making was the coding agent itself?

This is where Bureau comes in. It is not an LLM, and it is not the larger Bureau project that I discussed in my Learn. It is a separate, smaller project designed to replicate the fundamental architecture of Claude Code, while also having some features that I personally wanted in a coding agent.

## Where do you even start?

The starting point for this project was [Build Your Own X](https://github.com/codecrafters-io/build-your-own-x), a GitHub repository that collects tutorials for recreating existing technologies.

The main tutorial that the implementation followed as an architectural reference was [Building a Coding Agent From Scratch](https://github.com/itsdecodingai/building-a-coding-agent-from-scratch-course) by Decoding AI (Paul Iusztin). A second reference was the [Build Your Own Claude Code](https://github.com/codecrafters-io/build-your-own-claude-code) challenge by CodeCrafters. These resources cover the agent loop, model APIs, tool calling and permissions. The course goes considerably further than what Bureau currently implements.

I wanted to understand the fundamental mechanism before expanding the feature set. I set the requirements and directed four iterations of the project, using ChatGPT extensively to help translate my ideas into Python code, tests and documentation. This was an AI-assisted implementation, not an independently completed copy of every course exercise. I chose Arch Linux as the target because it is what I use, and asked for both a ZIP and a standalone shell installer.

## V1: Giving an LLM hands

First, what is the difference between an LLM and an agent?

Imagine I put you in a room with a computer and tell you that you aren't allowed to touch it. You can tell me what to type, but you can't type it yourself. Now imagine I give you a keyboard. Your intelligence hasn't necessarily increased, but your ability to use that intelligence has.

The LLM is the person. The harness is the keyboard.

The first step was to establish a connection to an LLM through an API. However, I didn't want Bureau to be tied to a single company's model. I wanted it to connect to both cloud models and models running locally on a computer. The implementation therefore uses provider adapters for OpenAI-compatible endpoints and Anthropic's native API. It supports local servers such as Ollama, LM Studio and llama.cpp, as well as several cloud providers.

The next step was giving the LLM a set of tools. These are ordinary Python functions, described to the model using a structured schema. For example, a tool called write_file receives a path and some content. The model doesn't actually open the file itself; the Python application interprets the request, checks its permissions and opens the file.

Let's visualize that a minute. I tell Bureau to create a Python calculator and make sure that it works. The interaction could look something like this:

1. Bureau sends my prompt, context and available tools to the model.
2. The model asks to create calculator.py.
3. Bureau validates the path, previews the change and asks for approval.
4. If I allow it, Bureau writes the file and sends the result back.
5. The model asks to run a test. Bureau asks before executing the command.
6. The model receives the test output and can decide whether it needs to fix the code.
7. The cycle continues until it finishes or reaches the step limit.

This is the agent loop, and without it Bureau would essentially just be a chatbot. V1 added reading, searching, writing, exact edits and shell execution, along with a basic approval mechanism. Five automated tests passed in the original V1 implementation.

## V2: Why does my agent forget everything?

One thing I wanted to add almost immediately was memory. There is something quite annoying about explaining how you like your code to be written, closing an application and having to explain it all over again.

But what does memory actually mean here? Bureau doesn't retrain the LLM. It stores information on disk and includes relevant instructions in later model requests. I wanted two separate scopes: global memories that apply to every project and project memories that only apply to a specific workspace.

The same idea applies to system prompts. For example, I can tell Bureau that I want it to explain its changes clearly, or that a particular project should use Python rather than JavaScript. These instructions can be saved instead of being repeated in every conversation.

I also asked for a proper TUI (terminal user interface). The application went from a basic command-line interaction to a full-screen curses interface with a conversation area, a model and task sidebar, and approval dialogs.

V2 introduced saved sessions, named model profiles, a task planner and Git tools. I wanted the agent's actions to be visible, and I wanted a way to undo direct file edits. The implementation added an undo mechanism for that purpose. The original V2 test suite grew to 14 tests.

## V3: Turning the terminal into a workspace

At this point I wanted to make the experience feel more like an actual product. I asked for a third version with considerably more personality.

V3, called Mission Control, introduced a searchable command palette, four themes, session statistics and a workspace dashboard. These were not just cosmetic changes. A coding agent might make several model requests and tool calls for one task, so displaying that activity helps the user understand what is going on.

I also wanted to separate planning from doing. Plan mode is read-only for the agent; Chat mode disables coding tools; Agent mode allows the actual tools according to the permission policy. This distinction matters because sometimes I want an AI to explain how it would change something, without it immediately starting to change it.

The checkpoint system was extended so direct edits could be undone after reopening a session. File attachments, reusable workflows and conversation exports were added. OpenAI-compatible model streaming allowed text and tool events to appear progressively instead of waiting for the entire response.

The automated suite increased to 24 tests, including simulated streamed tool calls and permission checks.

## V4: How much freedom should the AI have?

The fourth version, PULSE, is where I wanted Bureau to become much more interactive. I asked for a new animated onboarding process where the user could choose a local model, a cloud provider or a scripted offline demo.

Why would an AI coding agent have a demo that doesn't use AI? Because I wanted someone to be able to understand the interface and see the agent loop without needing an API key, an internet connection or a large model running on their computer.

The demo is intentionally scripted. It simulates a build, a bug fix or a code review, including tool requests and test output. It doesn't execute real commands, edit the real workspace or contact a model. The simulated results are not proof that an AI actually completed those tasks.

The other big thing I asked for was a permission system. There are four levels:

- Read-only: the agent cannot make project edits or execute shell commands.
- Standard: ask before edits and shell commands.
- Auto-approve edits: allow direct project edits but ask before shell commands.
- Full access: allow edits and shell execution without repeated approval.

Full access is not equivalent to giving Bureau root access, but it is still powerful. The shell runs with the user's own privileges, which means that it can potentially affect more than just the current project. That is why the implementation requires explicit confirmation and resets this permission on restart. Direct file tools are workspace-scoped, but the shell is not an operating-system sandbox.

This goes back to a question from my Learn article: how do we give an AI the freedom to be useful while still keeping control over what it does?

## Did it actually work?

The V4 Python application has 36 automated tests, all of which passed in the most recent local test run. The tests cover the core tools, memory, saved sessions, simulated provider responses, streaming, permissions, checkpoints and demo isolation. The development process also included terminal smoke tests of the interface and packaging.

There is still a difference between these tests and testing real models. Live inference with my own API accounts and local model installation still needs verification. Memory is stored locally rather than learned through model training, and the current implementation does not encrypt local state or sandbox shell commands.

I think this is an important distinction. Making something look finished and making it reliable enough to use on important projects are two different things.

## Can you try it yourself?

I have created a public GitHub repository for Bureau Replicate: [github.com/federiconassi15/bureau-replicate](https://github.com/federiconassi15/bureau-replicate).

It contains the project documentation, architecture, development history and a small interactive browser simulation of the agent loop. Download the demo HTML and open it in your browser if you want to explore it without installing anything. The original V4 Python application, installer and automated tests are also included in the repository.

You can find the ZIP and standalone shell installer in the repository's Releases tab. Running the application with the demo option requires no API key. If you want to use an actual model, onboarding allows you to configure a supported local or cloud endpoint. Make sure you use a trusted workspace and start with the standard permission level.

## What did this replicate actually show me?

The interesting part of this project isn't that I created another LLM, because I didn't. It is that a relatively small piece of software can give an existing LLM abilities that it didn't previously have.

The agent isn't magic. It is a loop, some tools, some context and a system that decides which actions are allowed to happen.

And yet, when all of those things work together, an AI that was originally designed to generate text can interact with a real computer.

In my Learn, I questioned whether making everything easier to have could make us lose some of the understanding that comes from creating it. My Replicate is an opportunity to look at the other side of that question. AI can help us create much faster, but I think the interesting part is understanding the systems we are asking it to create.

Maybe the future isn't just about who has access to the most intelligent LLM. Maybe it is also about who understands how to give that intelligence the right tools, context and boundaries.

That is what I wanted Bureau to explore.


---

## Post-Replicate development update — V5 NEXUS (December 2026)

The original TKS project ended at V4 PULSE. Since then, Bureau Replicate has been extended with a custom ReAct (reasoning and acting) module based on [Yao et al.'s paper](https://arxiv.org/abs/2210.03629). It makes the existing model/action/observation loop more explicit: each action is validated, the real outcome is returned to the model, and identical denied or stalled actions are stopped. V5 also adds a ChatGPT account connection through the official Codex CLI and native session launchers for Claude Code and Grok Build. Claude and Grok launch their own official agent; they do not supply subscription credentials to Bureau or run inside its ReAct loop. The original article above documents V1–V4, not these later changes. All 48 local automated tests passed; the Codex integration uses a mock CLI for testing and live subscription inference remains to be verified.

See the [current README](../README.md), [accounts guide](ACCOUNTS.md) and [ReAct architecture](REACT.md) to try the latest source.
