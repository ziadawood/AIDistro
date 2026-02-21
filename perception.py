from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
import json
import openai
from config.config_loader import get_config
from logger import get_logger

logger = get_logger(__name__)

class PerceptionInput(BaseModel):
    text: str
    preferences: Dict[str, Any] = Field(default_factory=dict)

class PerceptionOutput(BaseModel):
    intent: str
    entities: Dict[str, Any] = Field(default_factory=dict)
    context: str = ""
    raw_prompt: Optional[str] = None

class PerceptionModule:
    def __init__(self):
        self.config = get_config()
        if self.config.openai_api_key:
            openai.api_key = self.config.openai_api_key

    def parse_input(self, data: PerceptionInput) -> PerceptionOutput:
        """Parses user input using LLM to extract intent and entities."""
        if not self.config.openai_api_key:
            logger.warning("OPENAI_API_KEY not found. Using fallback parsing.")
            return self._fallback_parse(data.text)

        try:
            client = openai.OpenAI(api_key=self.config.openai_api_key)
            prompt = f"""
            Analyze the following user input for an AI Package Manager.
            User Input: "{data.text}"
            User Preferences: {json.dumps(data.preferences)}

            Extract:
            1. Intent (e.g., scaffold, install, publish, search, git_push, chat)
            2. Entities (target package name, project type, commit message, etc.)
            3. Context (any additional info)

            Respond ONLY in JSON format.
            """
            
            response = client.chat.completions.create(
                model="gpt-4o", # or gpt-3.5-turbo
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            
            parsed = json.loads(response.choices[0].message.content)
            return PerceptionOutput(
                intent=parsed.get("intent", "chat"),
                entities=parsed.get("entities", {}),
                context=parsed.get("context", ""),
                raw_prompt=prompt
            )
        except Exception as e:
            logger.error(f"LLM parsing failed: {e}")
            return self._fallback_parse(data.text)

    def _fallback_parse(self, text: str) -> PerceptionOutput:
        text = text.lower()
        if "scaffold" in text or "init" in text:
            return PerceptionOutput(intent="scaffold")
        elif "install" in text or "add" in text:
            return PerceptionOutput(intent="install")
        elif "publish" in text:
            return PerceptionOutput(intent="publish")
        elif "search" in text:
            return PerceptionOutput(intent="search")
        elif "push" in text or "commit" in text:
            return PerceptionOutput(intent="git_push")
        return PerceptionOutput(intent="chat", context="Falling back to chat mode.")
