#!/usr/bin/env python3
"""
run.py — DevAgent Swarm with Live UI Streaming

Usage (Headless):
    python run.py --repo https://github.com/user/repo --task "Add dark mode" --reviewer user

Usage (Interactive):
    python run.py
"""
import os
import sys
import json
import time
import subprocess
import shutil
import click
import threading
import webbrowser
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from github import Github, Auth
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel

console = Console()
load_dotenv()

WORKSPACE = Path(__file__).parent / "workspace"

def get_repo_name(repo_url: str) -> str:
    url = repo_url.rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]
    return url.split("github.com/")[-1]

def git(args: list[str], cwd: Path) -> str:
    result = subprocess.run(
        ["git"] + args,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        check=True
    )
    return result.stdout.strip()

def _start_dashboard_server(state_file: Path):
    """Start the dashboard server in a background thread."""
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        import ui.server as srv
        t = threading.Thread(
            target=srv.start, args=(state_file,), daemon=True
        )
        t.start()
        threading.Timer(1.0, lambda: webbrowser.open("http://localhost:8765")).start()
    except Exception as e:
        console.print(f"[yellow]⚠️ Could not start dashboard: {e}[/yellow]")

def update_state(state_file: Path, **kwargs):
    state = {}
    if state_file.exists():
        try:
            state = json.loads(state_file.read_text())
        except:
            pass
    state.update(kwargs)
    state_file.write_text(json.dumps(state, indent=2))

def parse_claude_stream(process, state_file: Path):
    """Read the JSON streams from Claude and update Terminal + Web UI"""
    
    logs = []

    def log_to_state(agent, msg):
        time_str = datetime.now().strftime("%H:%M:%S")
        logs.append({"time": time_str, "agent": agent, "msg": msg})
        update_state(state_file, log=logs)

    for line in iter(process.stdout.readline, ""):
        if not line:
            break
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            continue

        # Look for text outputs or tool uses
        if data.get("type") == "assistant" and "message" in data:
            for item in data["message"].get("content", []):
                if item.get("type") == "text":
                    text = item.get("text", "").strip()
                    if text:
                        console.print(f"[dim]{text}[/dim]")
                        log_to_state("Omni-Agent", text[:100] + ("..." if len(text) > 100 else ""))
                
                elif item.get("type") == "tool_use":
                    tool = item.get("name")
                    tool_input = item.get("input", {})
                    
                    # Try to extract the most relevant detail (command, path, etc)
                    detail = ""
                    if "command" in tool_input:
                        detail = f": {tool_input['command']}"
                    elif "path" in tool_input or "file paths" in tool_input:
                        path_str = tool_input.get("path") or tool_input.get("file paths")
                        detail = f": {path_str}"
                    elif "query" in tool_input:
                        detail = f": {tool_input['query']}"
                    
                    console.print(f"[bold magenta]🛠️  Using Tool: {tool}[/bold magenta][magenta]{detail}[/magenta]")
                    log_to_state("Omni-Agent", f"Executed tool: {tool}{detail}")

        elif data.get("type") == "result" and "result" in data:
            console.print(f"[bold green]✅ Agent cycle completed[/bold green]")
            log_to_state("Omni-Agent", "Finished cycle")
            
@click.command()
@click.option("--repo", "-r", help="GitHub repository URL")
@click.option("--task", "-t", help="Task description")
@click.option("--reviewer", "-R", help="GitHub username to assign reviewer")
def main(repo, task, reviewer):
    console.print(Panel.fit(
        "[bold cyan]🤖 DevAgent Swarm Interface[/bold cyan]\n"
        "[dim]Enter your task details below. Press Enter to submit.[/dim]",
        border_style="cyan"
    ))

    if not repo:
        repo = Prompt.ask("[bold blue]📦 GitHub Repository URL[/bold blue]")
    if not task:
        task = Prompt.ask("[bold yellow]🎯 What would you like the Swarm to build?[/bold yellow]")
    if reviewer is None:
        reviewer = Prompt.ask("[bold magenta]👤 Reviewer Username[/bold magenta] [dim](optional)[/dim]", default="")

    console.print("\n[bold green]🚀 Launching DevAgent Swarm...[/bold green]")

    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    gh_token = os.environ.get("GITHUB_TOKEN", "")

    if not api_key:
        console.print("[bold red]❌ Error:[/bold red] ANTHROPIC_API_KEY is not set in .env")
        sys.exit(1)
    if not gh_token:
        console.print("[bold red]❌ Error:[/bold red] GITHUB_TOKEN is not set in .env")
        sys.exit(1)

    try:
        repo_name = get_repo_name(repo)
    except Exception:
        console.print(f"[bold red]❌ Invalid GitHub URL:[/bold red] {repo}")
        sys.exit(1)
        
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = WORKSPACE / f"{repo_name.split('/')[-1]}_{run_id}"
    repo_dir = run_dir / "repo"
    
    # Initialize State
    state_file = run_dir / "state.json"
    run_dir.mkdir(parents=True, exist_ok=True)
    
    update_state(state_file, 
        task=task, repo_url=repo, reviewer=reviewer, status="running", started_at=datetime.utcnow().isoformat()
    )

    # 1. Clone repository
    console.print(f"\n[cyan]📦 Cloning {repo}...[/cyan]")
    update_state(state_file, status="cloning", log=[{"time": datetime.now().strftime("%H:%M:%S"), "agent": "System", "msg": f"Cloning {repo}"}])
    
    clone_url = repo.replace("https://", f"https://{gh_token}@")
    try:
        subprocess.run(["git", "clone", clone_url, str(repo_dir)], check=True, stdout=subprocess.DEVNULL)
    except subprocess.CalledProcessError as e:
        console.print(f"[bold red]❌ Failed to clone repository.[/bold red]")
        sys.exit(1)
    
    # Start Web Dashboard UI
    _start_dashboard_server(state_file)
    
    # 2. Configure Claude Code CLI
    console.print("\n[magenta]🧠 Handing off to Omni-Agent...[/magenta]\n")
    update_state(state_file, status="running", log=[{"time": datetime.now().strftime("%H:%M:%S"), "agent": "Omni-Agent", "msg": "Started autonomous thought loop"}])
    
    prompt = f"""You are an autonomous engineering agent inside the official Claude Code CLI.
Your task is: {task}
Explore, plan, code, test, and self-review. Be concise. Exit autonomously when completely finished."""

    env = os.environ.copy()
    claude_bin = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
    
    try:
        # Run natively with stream-json
        process = subprocess.Popen(
            [claude_bin, "--print", "--dangerously-skip-permissions", "--effort", "low", 
             "--model", "claude-3-5-haiku-20241022", "--exclude-dynamic-system-prompt-sections",
             "--output-format", "stream-json", "--verbose", prompt],
            cwd=str(repo_dir),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        parse_claude_stream(process, state_file)
        process.wait()
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Claude Code encountered an error: {e}[/bold red]")
        sys.exit(1)

    # 3. Check for modifications
    console.print("\n[cyan]🔬 Checking changes...[/cyan]")
    status_str = git(["status", "--porcelain"], repo_dir)
    update_state(state_file, status="committing")
    
    if not status_str:
        console.print("[bold yellow]⚠️ No files were modified by Claude. Exiting.[/bold yellow]")
        update_state(state_file, status="done")
        sys.exit(0)

    # 4. Commit and Push
    console.print("[green]🚀 Committing to new branch...[/green]")
    safe_task = re.sub(r'[^a-zA-Z0-9]', '-', task.lower())[:30]
    branch_name = f"ai-feature/{safe_task}"
    git(["checkout", "-b", branch_name], repo_dir)
    git(["add", "-A"], repo_dir)
    git(["commit", "-m", f"feat: {task[:50]}"], repo_dir)
    git(["push", "-u", "origin", branch_name], repo_dir)

    # 5. Open PR
    console.print(f"[blue]🔀 Creating Pull Request...[/blue]")
    gh = Github(auth=Auth.Token(gh_token))
    github_repo = gh.get_repo(repo_name)
    try:
        pr = github_repo.create_pull(
            title=task[:70] + "..." if len(task) > 70 else task,
            body=f"Automated PR generated by DevAgent Swarm.\\n\\n**Task:** {task}",
            head=branch_name,
            base=github_repo.default_branch
        )
        if reviewer:
            try:
                pr.create_review_request(reviewers=[reviewer])
            except:
                pass
        
        console.print(f"\n[bold green]✅ Success! PR created:[/bold green] {pr.html_url}")
        update_state(state_file, status="done", pr_url=pr.html_url)
    except Exception as e:
        console.print(f"\n[bold red]❌ Failed to create PR:[/bold red] {e}")
        update_state(state_file, status="failed")

if __name__ == "__main__":
    main()
