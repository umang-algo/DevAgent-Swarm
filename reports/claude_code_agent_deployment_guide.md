# 🤖 Claude Code: Agent Deployment Guide

This guide will walk you through the process of installing Claude Code on your Mac, authenticating, and building your first custom agent using the official Agent SDK scaffolding tools.

> [!IMPORTANT]
> **Prerequisites**
> - You need a Mac (macOS).
> - You must have an active Anthropic Claude Pro, Team, or Enterprise subscription, or API billing enabled.
> - Ensure you have either `npm` (Node.js) or `Python` installed depending on which language you want to build your agent in.

---

## Part 1: Installing Claude Code on macOS

Anthropic provides two official ways to install Claude Code on a Mac. Open your terminal application and execute **one** of the following commands:

### Option A: Official Installer (Recommended)
This script will detect your architecture and install the native binary.
```bash
curl -fsSL https://claude.ai/install.sh | bash
```

### Option B: Homebrew
If you prefer managing packages with Homebrew, you can install the cask.
```bash
brew install --cask claude-code
```

---

## Part 2: Authentication

Before you can use Claude Code or the Agent SDK, you must authenticate your terminal with your Anthropic account.

1. In your terminal, run the login command:
   ```bash
   claude auth login
   ```
2. This will open a browser window.
3. Sign in to your Anthropic account and grant the necessary permissions.
4. Return to your terminal; you should see a success message.

---

## Part 3: Scaffolding Your Custom Agent

Claude Code ships with an official plugin called `agent-sdk-dev` that makes bootstrapping a new agent incredibly simple by generating all the boilerplate and configuration for you.

### 1. Create a Project Directory
Create an empty folder for your new agent and navigate into it:
```bash
mkdir my-custom-agent
cd my-custom-agent
```

### 2. Launch Claude Code
Start the interactive terminal UI:
```bash
claude
```

### 3. Run the App Generator
In the Claude Code prompt, invoke the special scaffolding command:
```bash
/new-sdk-app my-custom-agent
```

### 4. Answer the Interactive Prompts
Claude Code will ask you a series of setup questions to tailor the boilerplate to your needs. Provide your preferences for:
- **Language:** Choose between `TypeScript` and `Python`.
- **Agent Type:** Are you building a `coding` agent, a `business` workflow agent, or a `custom` agent?
- **Starting Point:** Do you want a `minimal` setup, a `basic` setup, or a specific template?
- **Tooling:** Choose your package manager (e.g., `npm`/`yarn`/`pnpm` for TypeScript, or `pip`/`poetry` for Python).

---

## Part 4: Automatic Verification & Development

Once you have answered the prompts, Claude Code takes over and automatically performs the following actions:

1. **Creates Files:** It generates your `package.json` or `requirements.txt`, the agent source code files, and a `.env.example` file.
2. **Installs Dependencies:** It installs the latest version of the official Claude Agent SDK.
3. **Runs Verification:** It automatically invokes an internal quality-assurance agent (`agent-sdk-verifier-ts` or `agent-sdk-verifier-py`). This agent reads your freshly generated code, checks it against Anthropic's official documentation, and outputs a report detailing any warnings or issues.

> [!TIP]
> **Continuous Verification**
> Whenever you make significant changes to your agent's code, you can ask Claude Code to review it by simply typing: *"Verify my SDK application"* in the prompt.

### Final Steps to Run Your Agent

1. **Configure Environment Variables:**
   Rename the generated `.env.example` to `.env` and add your Anthropic API key:
   ```bash
   echo "ANTHROPIC_API_KEY=your_actual_api_key_here" > .env
   ```

2. **Start the Agent:**
   Use the appropriate command based on your chosen language.
   
   **For TypeScript:**
   ```bash
   npm start
   ```
   
   **For Python:**
   ```bash
   python main.py
   ```

You have now successfully deployed Claude Code on your system and built a working custom agent!
