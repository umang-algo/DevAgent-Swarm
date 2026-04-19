# 🏛️ End-to-End Enterprise Architecture: Jira + Claude Code (Amazon Bedrock)

This architecture document visualizes the automated flow where a human assigns a ticket to the AI, Claude Code autonomously builds the fix securely inside your corporate infrastructure using Amazon Bedrock, and hands the finalized code to a human engineer for review.

### 🗺️ System Interaction Flow

```mermaid
graph LR
    classDef aws fill:#FF9900,stroke:#232F3E,stroke-width:2px,color:white;
    classDef atlassian fill:#0052CC,stroke:#0747A6,stroke-width:2px,color:white;
    classDef claude fill:#D97757,stroke:#A15440,stroke-width:2px,color:white;
    classDef git fill:#F05032,stroke:#C53218,stroke-width:2px,color:white;
    classDef people fill:#232F3E,stroke:#1A232E,stroke-width:2px,color:white,rx:15px,ry:15px;

    User["👩‍💻 Product Manager / QA"]:::people
    Reviewer["🧑‍💻 App Engineer"]:::people

    subgraph "Issue Management"
        Jira["🟦 Jira Software"]:::atlassian
    end

    subgraph "CI/CD Orchestrator"
        Webhook["📡 Webhook Trigger"]
        IssueData["📋 Ticket Metadata"]
        Checkout["📦 Checkout Repo"]
        ClaudeCode["🤖 Claude CLI Agent"]:::claude
        GitPush["🚀 Push & Open PR"]
    end

    subgraph "AI Infrastructure"
        Bedrock["☁️ Amazon Bedrock"]:::aws
    end

    subgraph "Source Control"
        Repo["📊 Git Repository"]:::git
        PR["🔀 Merge Request"]:::git
    end

    %% Communication Flow
    User -->|1. Assign AI Ticket| Jira
    Jira -->|2. HTTP Webhook| Webhook
    Webhook --> IssueData
    IssueData --> Checkout
    Checkout --> ClaudeCode
    
    ClaudeCode <-->|3. IAM API Calls| Bedrock
    ClaudeCode <-->|4. Edit Files & Test| Repo

    ClaudeCode -->|5. Fix Confirmed| GitPush
    GitPush -->|6. Push 'ai-fix'| Repo
    GitPush -->|7. Open PR/MR| PR
    GitPush -->|8. Set 'In Review'| Jira
    
    PR -->|9. Review & Merge| Reviewer
```

### 🔄 Autonomous Resolution Sequence

```mermaid
sequenceDiagram
    autonumber
    actor PM as PM / QA Team
    participant Jira as Jira Ticketing
    participant CICD as CI/CD Pipeline
    participant ClaudeCode as Claude Agent
    participant Bedrock as AWS Bedrock
    participant Git as Git Repo
    actor Dev as Reviewer

    PM->>Jira: Assign Issue to 'Claude AI'
    Jira->>CICD: Webhook Triggered
    
    rect rgb(240, 240, 240)
        Note over CICD,ClaudeCode: Pipeline Execution Starts
        CICD->>Jira: Fetch Issue Details
        Jira-->>CICD: Title, Description, Acceptance
        CICD->>Git: Checkout new branch
        CICD->>ClaudeCode: Exec: `claude -p "Fix this Bug..."`
    end

    rect rgb(255, 245, 230)
        Note over ClaudeCode,Bedrock: Autonomous Resolution Loop
        ClaudeCode->>Bedrock: Prompt: Analyzes Issue
        Bedrock-->>ClaudeCode: Decide: Evaluate code
        ClaudeCode->>CICD: Tool: grep_search / view_file
        
        ClaudeCode->>Bedrock: Prompt: "Here is code, how to fix?"
        Bedrock-->>ClaudeCode: Decide: Edit securely
        ClaudeCode->>CICD: Tool: Edit file

        ClaudeCode->>Bedrock: Prompt: "Edited. What next?"
        Bedrock-->>ClaudeCode: Decide: Test it
        ClaudeCode->>CICD: Tool: Run `npm run test`
    end

    ClaudeCode->>CICD: Process Exits (0)
    
    rect rgb(220, 240, 220)
        Note over CICD,Dev: Handoff Phase
        CICD->>Git: Push Branch to Remote
        CICD->>Git: Create Merge Request
        CICD->>Jira: Transition to "In Review"
        Git->>Dev: Notify Reviewer
        Dev->>Git: Review Code & Merge
    end
```

### 🏗️ Why this Architecture Excels for Corporate IT

1. **Information Security boundary:** Your source code never leaves your VPC boundary if using AWS CodeBuild, and the AI context is strictly isolated out to your dedicated Amazon Bedrock endpoint using AWS IAM Role authentication. 
2. **Asynchronous Scaling:** Instead of developers blocking their local terminals waiting for an AI to generate a large refactor, human product teams essentially queue tasks for cloud-based agents.
3. **No Direct Production Commits:** Because Claude Code is orchestrating a Merge Request (and not pushing direct to `master`), human compliance and standard CI tests serve as safety rails.
