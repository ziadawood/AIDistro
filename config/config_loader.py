import os
import json
from pathlib import Path
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load .env if present
load_dotenv()

class ConfigSchema(BaseModel):
    openai_api_key: Optional[str] = Field(default=os.getenv("OPENAI_API_KEY"))
    aws_access_key_id: Optional[str] = Field(default=os.getenv("AWS_ACCESS_KEY_ID"))
    aws_secret_access_key: Optional[str] = Field(default=os.getenv("AWS_SECRET_ACCESS_KEY"))
    aws_region: str = Field(default=os.getenv("AWS_REGION", "us-east-1"))
    s3_bucket_name: Optional[str] = Field(default=os.getenv("S3_BUCKET_NAME"))
    registry_url: str = Field(default=os.getenv("REGISTRY_URL", "https://api.aidistro.io"))
    registry_token: Optional[str] = Field(default=os.getenv("REGISTRY_TOKEN"))
    config_dir: str = Field(default=os.getenv("AIDISTRO_CONFIG_DIR", "~/.aidistro"))

class ConfigLoader:
    def __init__(self):
        self.config = self._load_all_configs()

    def _load_all_configs(self) -> ConfigSchema:
        # 1. Start with defaults
        data = {}

        # 2. Global config (~/.aidistro/config.json)
        global_path = Path(os.path.expanduser("~/.aidistro/config.json"))
        if global_path.exists():
            with open(global_path, "r") as f:
                data.update(json.load(f))

        # 3. Local config (.aidistro.json)
        local_path = Path(".aidistro.json")
        if local_path.exists():
            with open(local_path, "r") as f:
                data.update(json.load(f))

        # 4. Environment variables (already handled by Field defaults, but we can override)
        # We consolidate here for final schema validation
        return ConfigSchema(**data)

def get_config() -> ConfigSchema:
    return ConfigLoader().config
