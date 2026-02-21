# AIDistro — Enterprise AI Package Manager

AIDistro is a production-ready AI Package Manager built with a modular cognitive architecture. It automates the lifecycle of AI agents, skills, and workflows from scaffolding to registry distribution and GitHub synchronization.

## Architecture Diagram (ASCII)

```text
+-----------------------------------------------------------+
|                      USER INTERFACE                       |
|          (CLI / main.py Interactive Agent Loop)           |
+-----------------------------+-----------------------------+
                              |
                              v
+-----------------------------------------------------------+
|                   COGNITIVE ARCHITECTURE                  |
|                                                           |
|  [ Perception ] ----> [ Decision ] ----> [ Action ]      |
|        ^                 ^                  |             |
|        |                 |                  v             |
|        +-------[ Memory ]<------------------+             |
|             (Local JSON / S3)                             |
+-----------------------------+-----------------------------+
                              |
                              v
+-----------------------------------------------------------+
|                      ENGINE LAYER                         |
|                                                           |
|  [ Scaffold ]    [ Registry ]    [ GitHub ]    [ S3 ]     |
|   Manifests/      Publish/       Git Sync     Remote      |
|   Templates       Install                     Storage     |
+-----------------------------------------------------------+
```

## Cognitive Layer Explanation

1.  **Perception (`perception.py`)**: Interfaces with LLMs (GPT-4o) to parse unstructured user input into structured intents and entities using Pydantic schemas. Includes heuristic fallbacks if the LLM is unavailable.
2.  **Memory (`memory.py`)**: Persistent storage for user preferences and historical data. Supports local JSON files and remote S3 synchronisation.
3.  **Decision (`decision.py`)**: The reasoning core. It combines perceptions with memories to select the best "Policy" (Action) and generates a multi-step execution plan.
4.  **Action (`action.py`)**: The execution dispatcher. It takes the decision plan and invokes the specialized engines (Scaffold, Registry, GitHub).

## CLI Usage

### Initialization
```bash
python cli.py init my-agent --type agent
```

### Registry Actions
```bash
python cli.py login <token>
python cli.py search "voice-skill"
python cli.py add voice-skill
python cli.py publish
```

### GitHub Synchronization
```bash
python cli.py push "Initial project commit"
```

## Agentic Flow (Interactive Mode)

Run the full autonomous loop:
```bash
python main.py
```
This will:
1.  Ask for your preferences (likes, location, topics, taste).
2.  Store them in memory.
3.  Await your commands (e.g., "scaffold a new skill for image generation").
4.  Perceive, Decide, and Act autonomously.

## Template System

The scaffolding engine supports four primary templates:
- `agent`: Full cognitive loop template.
- `skill`: Modular AI capability.
- `workflow`: Choreographed sequence of skills.
- `integration`: Connector for external APIs.

## GitHub Automation

The `github.py` module uses `GitPython` to:
1.  `git add .`
2.  `git commit -m "..."`
3.  `git push origin main` (note: push is simulated in this version for safety).

## Real-World Use Cases

AIDistro is designed for enterprise environments where AI logic needs to be modular, versioned, and easily distributable.

### 1. Rapid Prototyping of Specialized AI Agents
**Scenario**: A company needs to quickly deploy a "Customer Feedback Analyzer" agent that uses specific NLP skills for sentiment and entity extraction.
- **Workflow**: 
  1. The developer runs `python cli.py init feedback-analyzer`.
  2. They add specialized pre-built skills: `python cli.py add sentiment-cli` and `python cli.py add entity-extractor`.
  3. The agent is ready with a standardized cognitive loop, saving days of architectural setup.

### 2. Fleet Management and Logic Distribution
**Scenario**: A DevOps team manages 100+ edge-deployed agents for inventory prediction. They need to update the prediction logic across the entire fleet simultaneously.
- **Workflow**:
  1. Developers improve the prediction "skill" locally.
  2. They run `python cli.py push "Improved LSTM prediction weights"` to sync with GitHub.
  3. They run `python cli.py publish` to push the new version to the Central Registry and S3.
  4. Edge agents pull the updated logic automatically via the `Memory` and `Registry` sync modules.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
```
