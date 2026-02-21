from typing import List, Dict, Any, Optional
from enum import Enum
from pydantic import BaseModel, Field
import json
import openai
from config.config_loader import get_config
from logger import get_logger
from perception import PerceptionOutput

logger = get_logger(__name__)

class Policy(str, Enum):
    SCAFFOLD = "scaffold"
    INSTALL = "install"
    PUBLISH = "publish"
    SEARCH = "search"
    GITHUB = "git_push"
    CHAT = "chat"

class DecisionInput(BaseModel):
    perception: PerceptionOutput
    memories: Dict[str, Any] = Field(default_factory=dict)

class ActionStep(BaseModel):
    step_id: int
    action: str
    params: Dict[str, Any] = Field(default_factory=dict)

class DecisionOutput(BaseModel):
    policy: Policy
    plan: List[ActionStep]
    rationale: str

class DecisionModule:
    def __init__(self):
        self.config = get_config()

    def make_decision(self, data: DecisionInput) -> DecisionOutput:
        """Processes perception and memories to select a policy and create a plan."""
        if not self.config.openai_api_key:
            return self._heuristic_decision(data)

        try:
            client = openai.OpenAI(api_key=self.config.openai_api_key)
            prompt = f"""
            As an AI Package Manager agent, decide the next course of action.
            Perception: {data.perception.model_dump_json()}
            Memories: {json.dumps(data.memories)}

            Available Policies: scaffold, install, publish, search, git_push, chat.

            Respond ONLY in JSON format following this schema:
            {{
                "policy": "policy_name",
                "plan": [
                    {{"step_id": 1, "action": "action_description", "params": {{}}}}
                ],
                "rationale": "reasoning behind this decision"
            }}
            """
            
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            
            parsed = json.loads(response.choices[0].message.content)
            return DecisionOutput(**parsed)
        except Exception as e:
            logger.error(f"LLM decision failed: {e}")
            return self._heuristic_decision(data)

    def _heuristic_decision(self, data: DecisionInput) -> DecisionOutput:
        policy_map = {
            "scaffold": Policy.SCAFFOLD,
            "install": Policy.INSTALL,
            "publish": Policy.PUBLISH,
            "search": Policy.SEARCH,
            "git_push": Policy.GITHUB,
            "chat": Policy.CHAT
        }
        
        intent = data.perception.intent
        policy = policy_map.get(intent, Policy.CHAT)
        
        return DecisionOutput(
            policy=policy,
            plan=[ActionStep(step_id=1, action=f"execute_{policy.value}", params=data.perception.entities)],
            rationale="Heuristic fallback based on perceived intent."
        )
