from typing import Dict, Any, Optional
from pydantic import BaseModel
from decision import DecisionOutput
from logger import get_logger

logger = get_logger(__name__)

class ActionInput(BaseModel):
    decision: DecisionOutput

class ActionResult(BaseModel):
    success: bool
    output: str = ""
    error: Optional[str] = None

class ActionModule:
    def __init__(self, scaffold_engine=None, registry_client=None, git_bot=None):
        self.scaffold = scaffold_engine
        self.registry = registry_client
        self.github = git_bot

    def execute(self, data: ActionInput) -> ActionResult:
        """Executes the steps defined in the decision output."""
        policy = data.decision.policy
        logger.info(f"Executing policy: {policy}")
        
        results = []
        for step in data.decision.plan:
            logger.info(f"Step {step.step_id}: {step.action}")
            result = self._dispatch(step.action, step.params)
            results.append(result)
            if not result.success:
                return result
        
        combined_output = "\n".join([r.output for r in results if r.output])
        return ActionResult(success=True, output=combined_output)

    def _dispatch(self, action_name: str, params: Dict[str, Any]) -> ActionResult:
        # This will be wired to actual engines in main.py
        if "scaffold" in action_name:
            if self.scaffold:
                return self.scaffold.run(params)
            return ActionResult(success=False, error="Scaffold engine not initialized.")
        
        if "install" in action_name or "add" in action_name:
            if self.registry:
                return self.registry.add(params.get("package_name"))
            return ActionResult(success=False, error="Registry client not initialized.")

        if "publish" in action_name:
            if self.registry:
                return self.registry.publish(params)
            return ActionResult(success=False, error="Registry client not initialized.")

        if "search" in action_name:
            if self.registry:
                return self.registry.search(params.get("query", ""))
            return ActionResult(success=False, error="Registry client not initialized.")

        if "git" in action_name or "push" in action_name:
            if self.github:
                return self.github.push(params)
            return ActionResult(success=False, error="GitHub bot not initialized.")

        if "chat" in action_name:
            return ActionResult(success=True, output="How can I help you today?")

        return ActionResult(success=True, output=f"Executed {action_name} (Simulation)")
