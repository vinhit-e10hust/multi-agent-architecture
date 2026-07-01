import os
from pathlib import Path
from types import SimpleNamespace
from openai import OpenAI, OpenAIError
import json
import time


def load_env():
    env_path = Path(__file__).with_name(".env")
    if env_path.exists():
        with env_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


class MockOpenAI:
    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, model, messages):
        prompt = messages[0]["content"]
        name = None
        for line in prompt.splitlines():
            if line.startswith("You are "):
                name = line.split("You are ", 1)[1].strip()
                break

        if name == "ManagerAgent":
            latest_agent = None
            latest_json = None
            lines = prompt.splitlines()
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith("Latest Agent:"):
                    latest_agent = stripped.split("Latest Agent:", 1)[1].strip()
                if stripped.startswith("Latest:"):
                    latest_json = stripped.split("Latest:", 1)[1].strip()
                    break

            if latest_agent == "ResearchAgent":
                content = json.dumps({
                    "thought": "Mock manager moves to coding.",
                    "delegate_to": "coder",
                    "message": "Design a FastAPI todo app with GET, POST, PUT, DELETE endpoints and in-memory storage."
                })
            elif latest_agent == "CodingAgent":
                content = json.dumps({
                    "thought": "Mock manager moves to review.",
                    "delegate_to": "reviewer",
                    "message": "Review the FastAPI app design and ensure the API structure is complete."
                })
            elif latest_agent == "ReviewerAgent":
                content = json.dumps({
                    "thought": "Mock manager ends the flow.",
                    "delegate_to": "done",
                    "message": "All agents have completed their roles."
                })
            else:
                content = json.dumps({
                    "thought": "Mock manager starts with research.",
                    "delegate_to": "research",
                    "message": "Gather requirements for the todo app and the REST endpoints."
                })
        elif name == "ResearchAgent":
            content = json.dumps({
                "thought": "Mock research completed.",
                "delegate_to": "coder",
                "message": "Design a FastAPI todo app with GET, POST, PUT, DELETE endpoints and in-memory storage."
            })
        elif name == "CodingAgent":
            content = json.dumps({
                "thought": "Mock code plan ready.",
                "delegate_to": "reviewer",
                "message": "Create FastAPI app with Todo model, route handlers, and example API structure."
            })
        elif name == "ReviewerAgent":
            content = json.dumps({
                "thought": "Mock review done.",
                "delegate_to": "done",
                "message": "The API plan is valid and ready to implement."
            })
        else:
            content = json.dumps({
                "thought": "Mock fallback response.",
                "delegate_to": "done",
                "message": "No valid agent identified."
            })

        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])


load_env()

api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_ADMIN_KEY")
if not api_key:
    print("Warning: Missing OpenAI credentials. Using mock OpenAI responses for local testing.")
    client = MockOpenAI()
else:
    client = OpenAI(api_key=api_key)

# ==========================
# Base Agent
# ==========================

class Agent:

    def __init__(self, name, role):

        self.name = name
        self.role = role
        self.memory = []

    def think(self, task):

        prompt = f"""
You are {self.name}

Role:
{self.role}

Memory:
{self.memory}

Current task:
{task}

Respond JSON:

{{
 "thought":"...",
 "delegate_to":"research|coder|reviewer|done",
 "message":"..."
}}
"""

        try:
            r = client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
        except OpenAIError as e:
            raise RuntimeError(
                f"OpenAI request failed: {e}"
            ) from e

        content = r.choices[0].message.content

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise ValueError(
                f"Invalid JSON response from model: {content}"
            ) from e

    def remember(self, x):
        self.memory.append(x)


# ==========================
# Specialized Agents
# ==========================

research = Agent(
    "ResearchAgent",
    """
Gather information.
Break problem down.
"""
)

coder = Agent(
    "CodingAgent",
    """
Produce implementation.
"""
)

reviewer = Agent(
    "ReviewerAgent",
    """
Validate quality.
Suggest fixes.
"""
)

manager = Agent(
    "ManagerAgent",
    """
Coordinate agents.
Decide next action.
"""
)


# ==========================
# Agent Registry
# ==========================

AGENTS = {
    "research": research,
    "coder": coder,
    "reviewer": reviewer
}


# ==========================
# Multi-Agent Runtime
# ==========================

class MultiAgentSystem:

    def __init__(self):

        self.shared_memory = []

    def save(self, msg):

        self.shared_memory.append(msg)

        for a in AGENTS.values():
            a.remember(msg)

        manager.remember(msg)

    def run(self, goal):

        task = goal

        for iteration in range(20):

            print("\n---")

            state = manager.think(task)

            print("Manager:", state)

            action = state["delegate_to"]

            if action == "done":

                return state["message"]

            agent = AGENTS[action]

            result = agent.think(
                state["message"]
            )

            print(agent.name, result)

            self.save(f"{agent.name}:{result}")

            latest_agent = agent.name
            latest_result = json.dumps(result, ensure_ascii=False)

            task = (
                f"""
Goal:
{goal}

Latest Agent: {latest_agent}
Latest: {latest_result}
"""
            )

            time.sleep(1)

        return "Stopped"


# ==========================
# Run
# ==========================

system = MultiAgentSystem()

output = system.run(
"""
Build a REST API
for todo app
using FastAPI
"""
)

print("\nFINAL:")
print(output)