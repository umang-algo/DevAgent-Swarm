# DevAgent Swarm 🤖

> **An autonomous, omniscient coding swarm. Give it a task. It clones your repo, drives the official Anthropic Claude Code CLI to write the code natively, streams its internal "thoughts" to a beautiful Web Dashboard, and opens a GitHub Pull Request — automatically.**

Built tightly around the official **Claude Code CLI** from Anthropic. Instead of reinventing custom agents in Python that struggle with context loops, we leverage Claude Code's native agentic flow (which flawlessly handles repository traversal, file reading, code editing, and bash execution). We wrapped it in a customized Python orchestration layer that exposes its internal thoughts via SSE streaming and automates the GitHub lifecycle.

---

## 🌟 Key Features

- **The Omni-Agent Engine:** Relies on Claude Code's compiled binary rather than brittle Python chains. It tests its own code, runs native terminals, and reviews its outputs automatically.
- **Server-Sent Events (SSE) Live Dashboard:** We completely invert Claude's `--print` suppression. The backend Python orchestrator forces Claude to emit a continuous JSON stream (`stream-json`), automatically parsing and blasting these internal tool-uses directly to your customized Localhost Web Dashboard.
- **Micro-Cost Architecture:** Defaults dynamically to **Claude 3.5 Haiku**. Combined with explicit `--exclude-dynamic-system-prompt-sections` flags to enforce maximum Prompt Caching, operations that usually cost $0.15 cost literally `$0.01` to execute.
- **Zero-Touch CI/CD Workflow:** Automatically creates an isolated workspace branch, builds the feature securely, commits the changes, and uses `PyGithub` to submit a finalized Pull Request with an assigned reviewer attached. 

---

## 🚀 Quick Start

### 1. Install Claude Code CLI
```bash
# Ensure Anthropic's official CLI is installed on your system
npm install -g @anthropic-ai/claude-code
# OR
curl -fsSL https://claude.ai/install.sh | bash
```

### 2. Install Project Dependencies
```bash
git clone https://github.com/umang-algo/DevAgent-Swarm.git
cd DevAgent-Swarm

# Install the Orchestrator dependencies
pip install -r requirements.txt
```

### 3. Configure Secrets
```bash
cp .env.example .env
```
Edit your `.env` strictly requiring two properties:
- `ANTHROPIC_API_KEY` — Required for the AI Swarm engine.
- `GITHUB_TOKEN` — Required from [github.com/settings/tokens](https://github.com/settings/tokens). It must possess the `repo` scope to clone branch and generate the PR securely.

### 4. Execute the Swarm
Start the system locally:

```bash
python3 run.py
```
The terminal will inject a beautiful Prompt UI. Throw in your target Repository URL, outline your Feature definition, and watch the Swarm spring to life.

It will immediately trigger the background `ui/server.py` threading system and automatically open `http://localhost:8765` so you can visually watch the automation process line-by-line!

---

## 🧠 Architecture Overview

We originally designed this architecture utilizing 6 massive custom Python micro-agents communicating over a Local JSON bus topology, before ripping it up to realize **Claude Code already does this flawlessly inside its binary.**

`run.py` acts as a slim, heavily optimized wrapper. It bypasses conventional LangChain limits and forces a headless execution environment (`--dangerously-skip-permissions`). By capturing stdout pipes natively inside `subprocess.Popen`, it safely decodes the AI's complex reasoning loops in real-time.
