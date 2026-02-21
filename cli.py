import typer
from typing import Optional
from logger import console, info, success, error
from registry import RegistryClient
from github import GitHubBot
from scaffold import ScaffoldEngine, TemplateType
from config.config_loader import get_config

app = typer.Typer(help="AIDistro — Enterprise AI Package Manager")

@app.command()
def init(
    name: str = typer.Argument(..., help="Project name"),
    type: str = typer.Option("agent", "--type", "-t", help="Project type (agent, skill, workflow, integration)")
):
    """Initialize a new AI project."""
    engine = ScaffoldEngine()
    engine.run({"package_name": name, "project_type": type})

@app.command()
def add(package: str):
    """Add a package from the registry."""
    registry = RegistryClient()
    registry.add(package)

@app.command()
def publish():
    """Publish the current project to the registry."""
    registry = RegistryClient()
    registry.publish({})

@app.command()
def login(token: str):
    """Login to the registry."""
    registry = RegistryClient()
    registry.login(token)

@app.command()
def whoami():
    """Display current logged-in user."""
    registry = RegistryClient()
    registry.whoami()

@app.command()
def search(query: str):
    """Search for packages in the registry."""
    registry = RegistryClient()
    registry.search(query)

@app.command()
def push(message: str = "Automated push via CLI"):
    """Commit and push changes to GitHub."""
    bot = GitHubBot()
    bot.push({"commit_message": message})

if __name__ == "__main__":
    app()
