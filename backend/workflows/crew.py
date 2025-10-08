# backend/crew.py

from crewai import Crew
from typing import Optional
from backend.agents.planning_agent import PlanningAgents
from backend.agents.automation_agent import AutomationAgents
from backend.agents.synthesis_agent import SynthesisAgents


class AutomationCrew:
    """
    The main workflow orchestrator for the browser automation crew.
    
    This class manages the complete three-stage pipeline:
    1. Planning Agent - Creates detailed execution plan
    2. Automation Agent - Executes browser automation
    3. Synthesis Agent - Formats and structures the results
    """

    def __init__(
        self, 
        objective: str, 
        output_format: str = "summary",
        verbose: bool = True
    ):
        """
        Initialize the AutomationCrew with objective and configuration.

        Args:
            objective (str): The high-level user goal to accomplish.
            output_format (str): Desired output format for synthesis.
                Options: 'json', 'markdown', 'summary', 'structured_list'.
                Defaults to 'summary'.
            verbose (bool): Enable detailed execution logging. Defaults to True.
        """
        self.objective = objective
        self.output_format = output_format
        self.verbose = verbose
        self._validate_output_format()

    def _validate_output_format(self):
        """
        Validates that the requested output format is supported.
        
        Raises:
            ValueError: If output_format is not in supported formats.
        """
        valid_formats = ['json', 'markdown', 'summary', 'structured_list']
        if self.output_format.lower() not in valid_formats:
            raise ValueError(
                f"Invalid output_format: '{self.output_format}'. "
                f"Must be one of: {', '.join(valid_formats)}"
            )

    def run(self) -> str:
        """
        Initializes and runs the entire three-agent crew workflow.

        The workflow executes in three stages:
        1. Planning: Decomposes objective into actionable steps
        2. Automation: Executes browser actions using the plan
        3. Synthesis: Formats results into requested output format

        Returns:
            str: The final synthesized output from the crew execution.

        Raises:
            Exception: If any stage of the workflow fails.
        """
        try:
            print(f"\n{'='*80}")
            print(f"🚀 Starting AutomationCrew Workflow")
            print(f"{'='*80}")
            print(f"📋 Objective: {self.objective}")
            print(f"📊 Output Format: {self.output_format.upper()}")
            print(f"{'='*80}\n")

            # --- Initialize Agents ---
            print("🤖 Initializing agents...")
            planning_agents = PlanningAgents()
            automation_agents = AutomationAgents()
            synthesis_agents = SynthesisAgents()

            planner = planning_agents.planning_agent()
            automation_specialist = automation_agents.automation_specialist_agent()
            synthesis_specialist = synthesis_agents.synthesis_specialist_agent()
            print("✅ All agents initialized\n")

            # --- Define Tasks ---
            print("📝 Creating task pipeline...")
            
            # Task 1: Planning
            planning_task = planning_agents.planning_task(
                agent=planner,
                user_objective=self.objective
            )

            # Task 2: Automation (depends on planning)
            automation_task = automation_agents.automation_task(
                agent=automation_specialist,
                plan="Execute the plan provided in the context."
            )
            automation_task.context = [planning_task]

            # Task 3: Synthesis (depends on automation)
            synthesis_task = synthesis_agents.synthesis_task(
                agent=synthesis_specialist,
                raw_data=None,  # Will use context from automation task
                output_format=self.output_format
            )
            synthesis_task.context = [automation_task]
            print("✅ Task pipeline created\n")

            # --- Create and Run the Crew ---
            print("🎬 Executing crew workflow...\n")
            crew = Crew(
                agents=[planner, automation_specialist, synthesis_specialist],
                tasks=[planning_task, automation_task, synthesis_task],
                verbose=self.verbose
            )

            # Execute the workflow
            result = crew.kickoff()

            print(f"\n{'='*80}")
            print(f"✅ Crew Workflow Completed Successfully")
            print(f"{'='*80}\n")

            return result

        except Exception as e:
            print(f"\n{'='*80}")
            print(f"❌ Crew Workflow Failed")
            print(f"{'='*80}")
            print(f"Error: {str(e)}\n")
            
            import traceback
            traceback.print_exc()
            
            raise

        finally:
            # Cleanup browser resources
            self._cleanup()

    def _cleanup(self):
        """
        Cleans up browser resources after workflow completion.
        
        This ensures proper disposal of Stagehand instances and
        prevents resource leaks.
        """
        try:
            from backend.tools.browser_tools import StagehandManager
            import asyncio

            loop = StagehandManager.get_or_create_loop()
            if loop and not loop.is_closed():
                loop.run_until_complete(StagehandManager.cleanup())
                print("🧹 Browser cleanup completed\n")
        except Exception as cleanup_error:
            print(f"⚠️  Cleanup warning: {str(cleanup_error)}\n")

    def get_configuration(self) -> dict:
        """
        Returns the current crew configuration.

        Returns:
            dict: Configuration parameters including objective and output format.
        """
        return {
            "objective": self.objective,
            "output_format": self.output_format,
            "verbose": self.verbose
        }


# Convenience function for quick execution
def run_automation(
    objective: str,
    output_format: str = "summary",
    verbose: bool = True
) -> str:
    """
    Convenience function to quickly run an automation workflow.

    Args:
        objective (str): The high-level user goal to accomplish.
        output_format (str): Desired output format. Defaults to 'summary'.
        verbose (bool): Enable detailed logging. Defaults to True.

    Returns:
        str: The final synthesized output.

    Example:
        >>> result = run_automation(
        ...     objective="Search Google for AI news",
        ...     output_format="markdown"
        ... )
    """
    crew = AutomationCrew(
        objective=objective,
        output_format=output_format,
        verbose=verbose
    )
    return crew.run()


if __name__ == "__main__":
    # Example usage
    result = run_automation(
        objective="Navigate to google.com and search for 'latest news on AI'.",
        output_format="markdown",
        verbose=True
    )
    
    print("\n" + "="*80)
    print("FINAL OUTPUT")
    print("="*80)
    print(result)
    print("="*80 + "\n")