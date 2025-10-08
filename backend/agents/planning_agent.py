# backend/agents/planning_agent.py

from crewai import Agent, Task
from backend.utils.schemas import Plan  # Schema for plan structure


class PlanningAgents:
    """
    This class encapsulates the planning agent and its associated task.
    """

    def planning_agent(self) -> Agent:
        """
        Creates the Senior Planning Analyst agent.

        Returns:
            Agent: Configured planning agent.
        """
        return Agent(
            role="Senior Planning Analyst",
            goal=(
                "To take a high-level user objective and decompose it into a detailed, "
                "step-by-step plan for a browser automation agent to execute. "
                "The plan must be logical, efficient, and unambiguous."
            ),
            backstory=(
                "You are an expert in web automation and workflow optimization. "
                "You have years of experience analyzing user requests and creating precise, "
                "machine-executable action plans. You are meticulous, logical, and your "
                "plans are flawless. You break down every task into its smallest "
                "possible, logical steps."
            ),
            verbose=True,
            allow_delegation=False
        )

    def planning_task(self, agent: Agent, user_objective: str) -> Task:
        """
        Creates the planning task for the agent.

        This task instructs the agent to create a plan based on the user's objective
        and specifies that the output must conform to the Pydantic 'Plan' schema.

        Args:
            agent (Agent): The planning agent.
            user_objective (str): High-level user goal.

        Returns:
            Task: Configured planning task.
        """
        return Task(
            description=(
                f"Create a detailed, step-by-step plan to achieve the following objective: '{user_objective}'.\n\n"
                "The plan should only include actions that can be executed in a web browser, such as navigate, click, type, and extract text.\n"
                "Each step must have:\n"
                " - 'action': one of [navigate, click, type, extract_text, screenshot]\n"
                " - 'target': the element or URL to interact with\n"
                " - 'description': a clear explanation of the step\n"
                " - optional 'text': if the action is 'type'\n\n"
                "The final output must be a JSON object conforming to the provided Plan schema."
            ),
            agent=agent,
            expected_output="A JSON object containing a list of steps, each with 'action', 'target', and 'description' fields, optionally 'text'.",
            output_json_schema=Plan.model_json_schema(),
        )
