import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
import boto3
from config.config_loader import get_config
from logger import get_logger

logger = get_logger(__name__)

class MemoryEntry(BaseModel):
    key: str
    value: Any
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    tags: List[str] = Field(default_factory=list)

class UserPreferences(BaseModel):
    likes: List[str] = Field(default_factory=list)
    location: str = ""
    favorite_topics: List[str] = Field(default_factory=list)
    taste: str = ""
    custom: Dict[str, Any] = Field(default_factory=dict)

class MemoryManager:
    def __init__(self, local_storage_path: str = "memory_store.json"):
        self.config = get_config()
        self.local_path = local_storage_path
        self.memory: Dict[str, MemoryEntry] = self._load_local()

    def _load_local(self) -> Dict[str, MemoryEntry]:
        if os.path.exists(self.local_path):
            with open(self.local_path, "r") as f:
                data = json.load(f)
                return {k: MemoryEntry(**v) for k, v in data.items()}
        return {}

    def save_local(self):
        with open(self.local_path, "w") as f:
            json.dump({k: v.model_dump() for k, v in self.memory.items()}, f, indent=2)

    def store(self, key: str, value: Any, tags: List[str] = None):
        entry = MemoryEntry(key=key, value=value, tags=tags or [])
        self.memory[key] = entry
        self.save_local()
        logger.info(f"Stored '{key}' in memory.")

    def retrieve(self, key: str) -> Optional[Any]:
        entry = self.memory.get(key)
        return entry.value if entry else None

    def sync_to_s3(self):
        if not self.config.s3_bucket_name:
            logger.warning("S3_BUCKET_NAME not set. Skipping S3 sync.")
            return

        try:
            s3 = boto3.client(
                "s3",
                aws_access_key_id=self.config.aws_access_key_id,
                aws_secret_access_key=self.config.aws_secret_access_key,
                region_name=self.config.aws_region
            )
            s3.put_object(
                Bucket=self.config.s3_bucket_name,
                Key="aidistro/memory_store.json",
                Body=json.dumps({k: v.model_dump() for k, v in self.memory.items()})
            )
            logger.info("Memory synced to S3.")
        except Exception as e:
            logger.error(f"S3 sync failed: {e}")

    def load_from_s3(self):
        if not self.config.s3_bucket_name:
            return

        try:
            s3 = boto3.client(
                "s3",
                aws_access_key_id=self.config.aws_access_key_id,
                aws_secret_access_key=self.config.aws_secret_access_key,
                region_name=self.config.aws_region
            )
            response = s3.get_object(Bucket=self.config.s3_bucket_name, Key="aidistro/memory_store.json")
            data = json.loads(response["Body"].read().decode("utf-8"))
            self.memory = {k: MemoryEntry(**v) for k, v in data.items()}
            self.save_local()
            logger.info("Memory loaded from S3.")
        except Exception as e:
            logger.error(f"S3 load failed: {e}")
