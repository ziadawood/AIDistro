import sys
from typing import Dict, Any
from perception import PerceptionModule, PerceptionInput
from memory import MemoryManager, UserPreferences
from decision import DecisionModule, DecisionInput
from action import ActionModule, ActionInput
from scaffold import ScaffoldEngine
from registry import RegistryClient
from github import GitHubBot
from logger import console, spinner, success, info, error

def run_agent_loop():
    console.print("[bold blue]========================================[/bold blue]")
    console.print("[bold cyan]   WELCOME TO AIDISTRO AGENT v0.1.0   [/bold cyan]")
    console.print("[bold blue]========================================[/bold blue]\n")

    # 1. Initialize Modules
    memory = MemoryManager()
    perception = PerceptionModule()
    decision = DecisionModule()
    
    # 2. Setup Action Engines
    scaffold = ScaffoldEngine()
    registry = RegistryClient()
    git_bot = GitHubBot()
    action = ActionModule(scaffold, registry, git_bot)

    # 3. Preference Intake
    info("Before we begin, tell me a bit about your preferences.")
    
    # Check if preferences already exist
    existing_prefs = memory.retrieve("user_preferences")
    if not existing_prefs:
        likes = console.input("[bold yellow]What are your favorite programming topics/languages? [/bold yellow]")
        location = console.input("[bold yellow]Where are you based? (location) [/bold yellow]")
        topics = console.input("[bold yellow]What AI topics interest you most? [/bold yellow]")
        taste = console.input("[bold yellow]How do you describe your taste (e.g., minimalist, enterprise, hacker)? [/bold yellow]")
        
        prefs = UserPreferences(
            likes=[l.strip() for l in likes.split(",")],
            location=location,
            favorite_topics=[t.strip() for t in topics.split(",")],
            taste=taste
        )
        memory.store("user_preferences", prefs.model_dump())
        success("Preferences saved to memory.")
    else:
        info("Loaded your preferences from memory.")
        prefs = UserPreferences(**existing_prefs)

    # 4. Agentic Flow Loop
    while True:
        try:
            user_input = console.input("\n[bold green]AIDistro > [/bold green]")
            if user_input.lower() in ["exit", "quit", "q"]:
                info("Goodbye!")
                break
            
            if not user_input.strip():
                continue

            with spinner("Perceiving intent"):
                p_input = PerceptionInput(text=user_input, preferences=prefs.model_dump())
                p_output = perception.parse_input(p_input)
            
            with spinner("Thinking and planning"):
                d_input = DecisionInput(perception=p_output, memories=memory.memory)
                d_output = decision.make_decision(d_input)
            
            info(f"Agent Decision: {d_output.rationale}")
            
            with spinner("Executing actions"):
                a_input = ActionInput(decision=d_output)
                a_result = action.execute(a_input)
            
            if a_result.success:
                if a_result.output:
                    console.print(f"\n[cyan]{a_result.output}[/cyan]")
                success("Action completed successfully.")
            else:
                error(f"Action failed: {a_result.error}")

        except KeyboardInterrupt:
            info("\nInterrupted. Exiting...")
            break
        except Exception as e:
            error(f"Error in agent loop: {e}")

if __name__ == "__main__":
    run_agent_loop()
