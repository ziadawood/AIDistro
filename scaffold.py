import os
import json
from enum import Enum
from typing import Dict, Any, List
from pydantic import BaseModel
from logger import get_logger, success, error

logger = get_logger(__name__)

class TemplateType(str, Enum):
    AGENT = "agent"
    SKILL = "skill"
    WORKFLOW = "workflow"
    INTEGRATION = "integration"

class Manifest(BaseModel):
    name: str
    description: str
    version: str = "0.1.0"
    project_type: TemplateType
    author: str = "Anonymous"

class ScaffoldEngine:
    def __init__(self, base_path: str = "."):
        self.base_path = base_path
        self.template_dir = os.path.join(base_path, "templates")

    def run(self, params: Dict[str, Any]) -> Any:
        # Import here to avoid circular dependencies if any
        from action import ActionResult
        
        project_name = params.get("package_name", "my_project")
        project_type = params.get("project_type", "agent")
        
        try:
            os.makedirs(project_name, exist_ok=True)
            
            # Create manifest
            manifest = Manifest(
                name=project_name,
                description=params.get("description", "A new AI project"),
                project_type=TemplateType(project_type)
            )
            
            with open(os.path.join(project_name, "aidistro.manifest.json"), "w") as f:
                json.dump(manifest.model_dump(), f, indent=2)
            
            # Create lockfile
            with open(os.path.join(project_name, "aidistro.lock.json"), "w") as f:
                json.dump({"version": "1.0", "dependencies": {}}, f, indent=2)
            
            # Create template file
            template_content = self._get_template_content(manifest.project_type)
            file_ext = "py"
            with open(os.path.join(project_name, f"main.{file_ext}"), "w") as f:
                f.write(template_content)
                
            success(f"Scaffolded new {project_type} project: {project_name}")
            return ActionResult(success=True, output=f"Project {project_name} initialized.")
        except Exception as e:
            error(f"Scaffolding failed: {e}")
            return ActionResult(success=False, error=str(e))

    def _get_template_content(self, ttype: TemplateType) -> str:
        templates = {
            TemplateType.AGENT: "# AI Agent Template\nclass Agent:\n    pass",
            TemplateType.SKILL: "# AI Skill Template\ndef skill():\n    pass",
            TemplateType.WORKFLOW: "# AI Workflow Template\nasync def workflow():\n    pass",
            TemplateType.INTEGRATION: "# AI Integration Template\nclass Integration:\n    pass"
        }
        return templates.get(ttype, "# New AI Component")
