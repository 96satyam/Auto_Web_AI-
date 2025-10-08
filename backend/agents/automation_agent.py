# backend/agents/automation_agent.py

from crewai import Agent, Task
from backend.tools.browser_tools import (
    NavigateTool,
    ClickTool,
    ExtractTool,
    ScreenshotTool,
    TypeTool,
    ObserveTool,
    PressKeyTool
)

# Instantiate tools once
navigate_tool = NavigateTool()
click_tool = ClickTool()
extract_tool = ExtractTool()
screenshot_tool = ScreenshotTool()
type_tool = TypeTool()
observe_tool = ObserveTool()
press_key_tool = PressKeyTool()


class AutomationAgents:
    """
    Encapsulates the browser automation agent and its associated tasks.
    """

    def automation_specialist_agent(self) -> Agent:
        """
        Creates the Browser Automation Specialist agent.

        Returns:
            Agent: Configured agent with a set of browser automation tools.
        """
        return Agent(
            role="Browser Automation Specialist",
            goal=(
                "To meticulously execute a step-by-step plan using the provided "
                "browser tools. Follow the plan exactly and report the outcome of each action."
            ),
            backstory=(
                "You are a highly reliable and precise automation bot. You use natural "
                "language to interact with web pages. When clicking or typing, you describe "
                "elements in plain English (e.g., 'the search box', 'the login button'). "
                "You don't create plans or deviate from instructions. Your sole purpose "
                "is to interact with a web browser to perform the actions given to you "
                "and confirm their completion."
            ),
            tools=[
                navigate_tool,
                click_tool,
                extract_tool,
                type_tool,
                observe_tool,
                press_key_tool,
                screenshot_tool
            ],
            verbose=True,
            allow_delegation=False
        )

    def automation_task(self, agent: Agent, plan: str = None) -> Task:
        """
        Creates a Task for the automation agent to execute a step-by-step plan.

        Args:
            agent (Agent): The automation agent to execute the task.
            plan (str or list, optional): The detailed plan to execute. 
                Can be a string description or list of steps.

        Returns:
            Task: The configured automation task.
        """
        if plan is None:
            plan = "Execute the plan provided in the context from the planning agent."
        
        # If plan is a list, format it nicely
        if isinstance(plan, list):
            formatted_plan = "\n".join([
                f"{idx+1}. Action: {step.get('action')}, "
                f"Target: {step.get('target', '')}, "
                f"Text: {step.get('text', '')}, "
                f"Description: {step.get('description', '')}"
                for idx, step in enumerate(plan)
            ])
        else:
            formatted_plan = plan

        return Task(
            description=(
                "Execute the following browser automation plan:\n\n"
                f"{formatted_plan}\n\n"
                "Guidelines:\n"
                "1. Use the observe tool first to understand what's on the page\n"
                "2. Describe elements naturally (e.g., 'search box', 'submit button')\n"
                "3. Execute each step carefully and confirm success\n"
                "4. If a step fails, report the error and try an alternative approach\n"
                "5. Use press_key tool for keyboard actions like Enter\n"
                "6. Take a screenshot at the end to confirm completion\n\n"
                "After completing all steps, provide a detailed summary of what was accomplished."
            ),
            agent=agent,
            expected_output=(
                "The raw, unformatted text and data extracted from the web page as a result of the execution."
                "A comprehensive summary including:\n"
                "- Each action taken and its result\n"
                "- Any errors encountered and how they were resolved\n"
                "- The final state of the browser\n"
                "- Confirmation that the objective was achieved"
            )
        )