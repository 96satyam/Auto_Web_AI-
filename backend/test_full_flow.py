# backend/test_full_flow.py

from dotenv import load_dotenv
import os
from crewai import Crew
from backend.agents.planning_agent import PlanningAgents
from backend.agents.automation_agent import AutomationAgents

# Load environment variables
load_dotenv()

# Set environment variables for Stagehand (if needed)
# Stagehand will automatically use these when initialized in tools
# Valid values for STAGEHAND_ENV: 'LOCAL' or 'BROWSERBASE'
os.environ.setdefault("STAGEHAND_API_KEY", os.getenv("STAGEHAND_API_KEY", ""))
os.environ.setdefault("STAGEHAND_ENV", "LOCAL")
os.environ.setdefault("STAGEHAND_HEADLESS", "false")


def main():
    print("--- Running Full Agent Flow ---")

    # User's objective
    user_objective = "Navigate to google.com and search for 'latest news on AI'."

    # Initialize agents
    planning_agents = PlanningAgents()
    automation_agents = AutomationAgents()

    planner = planning_agents.planning_agent()
    automation_specialist = automation_agents.automation_specialist_agent()

    # Planning task
    planning_task = planning_agents.planning_task(planner, user_objective)

    # Automation task (depends on planning task)
    automation_task = automation_agents.automation_task(
        agent=automation_specialist,
        plan="Execute the plan provided in the context."
    )
    automation_task.context = [planning_task]  # Ensure task dependency

    # Create crew
    crew = Crew(
        agents=[planner, automation_specialist],
        tasks=[planning_task, automation_task],
        verbose=True
    )

    try:
        # Run the crew
        result = crew.kickoff()

        print("\n--- Full Flow Result ---")
        print(result)
        
        return result
    
    except Exception as e:
        print(f"\n--- Error occurred ---")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()