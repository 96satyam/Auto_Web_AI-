# backend/test_full_flow.py

from dotenv import load_dotenv
import os
from crewai import Crew
from backend.agents.planning_agent import PlanningAgents
from backend.agents.automation_agent import AutomationAgents
from backend.agents.synthesis_agent import SynthesisAgents

# Load environment variables
load_dotenv()

# Set environment variables for Stagehand (if needed)
# Stagehand will automatically use these when initialized in tools
# Valid values for STAGEHAND_ENV: 'LOCAL' or 'BROWSERBASE'
os.environ.setdefault("STAGEHAND_API_KEY", os.getenv("STAGEHAND_API_KEY", ""))
os.environ.setdefault("STAGEHAND_ENV", "LOCAL")
os.environ.setdefault("STAGEHAND_HEADLESS", "false")


def main():
    print("--- Running Full Agent Flow with Synthesis ---")

    # User's objective
    user_objective = "Navigate to google.com and search for 'latest news on AI'."
    
    # Desired output format for synthesis
    # Options: 'json', 'markdown', 'summary', 'structured_list'
    output_format = "markdown"

    # Initialize agents
    planning_agents = PlanningAgents()
    automation_agents = AutomationAgents()
    synthesis_agents = SynthesisAgents()

    planner = planning_agents.planning_agent()
    automation_specialist = automation_agents.automation_specialist_agent()
    synthesis_specialist = synthesis_agents.synthesis_specialist_agent()

    # Task 1: Planning task
    planning_task = planning_agents.planning_task(planner, user_objective)

    # Task 2: Automation task (depends on planning task)
    automation_task = automation_agents.automation_task(
        agent=automation_specialist,
        plan="Execute the plan provided in the context."
    )
    automation_task.context = [planning_task]  # Ensure task dependency

    # Task 3: Synthesis task (depends on automation task)
    synthesis_task = synthesis_agents.synthesis_task(
        agent=synthesis_specialist,
        raw_data=None,  # Will use context from automation task
        output_format=output_format
    )
    synthesis_task.context = [automation_task]  # Ensure task dependency

    # Create crew with all three agents
    crew = Crew(
        agents=[planner, automation_specialist, synthesis_specialist],
        tasks=[planning_task, automation_task, synthesis_task],
        verbose=True
    )

    try:
        print(f"\n🎯 Objective: {user_objective}")
        print(f"📊 Output Format: {output_format.upper()}\n")
        
        # Run the crew
        result = crew.kickoff()

        print("\n" + "="*80)
        print("--- FINAL SYNTHESIZED OUTPUT ---")
        print("="*80)
        print(result)
        print("="*80 + "\n")
        
        return result
    
    except Exception as e:
        print(f"\n--- Error occurred ---")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        # Cleanup Stagehand instance
        try:
            from backend.tools.browser_tools import StagehandManager
            import asyncio
            
            loop = StagehandManager.get_or_create_loop()
            if not loop.is_closed():
                loop.run_until_complete(StagehandManager.cleanup())
                print("✅ Browser cleanup completed")
        except Exception as cleanup_error:
            print(f"⚠️ Cleanup warning: {str(cleanup_error)}")


def test_different_formats():
    """
    Test function to demonstrate different output formats.
    """
    print("\n" + "="*80)
    print("--- Testing Different Output Formats ---")
    print("="*80 + "\n")
    
    formats = ['summary', 'json', 'markdown', 'structured_list']
    
    for fmt in formats:
        print(f"\n{'─'*80}")
        print(f"Testing format: {fmt.upper()}")
        print(f"{'─'*80}\n")
        
        # User's objective (simpler for testing)
        user_objective = "Navigate to google.com and search for 'Python programming'."
        
        # Initialize agents
        planning_agents = PlanningAgents()
        automation_agents = AutomationAgents()
        synthesis_agents = SynthesisAgents()
        
        planner = planning_agents.planning_agent()
        automation_specialist = automation_agents.automation_specialist_agent()
        synthesis_specialist = synthesis_agents.synthesis_specialist_agent()
        
        # Create tasks
        planning_task = planning_agents.planning_task(planner, user_objective)
        
        automation_task = automation_agents.automation_task(
            agent=automation_specialist,
            plan="Execute the plan provided in the context."
        )
        automation_task.context = [planning_task]
        
        synthesis_task = synthesis_agents.synthesis_task(
            agent=synthesis_specialist,
            raw_data=None,
            output_format=fmt
        )
        synthesis_task.context = [automation_task]
        
        # Create crew
        crew = Crew(
            agents=[planner, automation_specialist, synthesis_specialist],
            tasks=[planning_task, automation_task, synthesis_task],
            verbose=False  # Less verbose for testing
        )
        
        try:
            result = crew.kickoff()
            print(f"\n✅ Result for {fmt.upper()}:")
            print(f"{'-'*80}")
            print(result)
            print(f"{'-'*80}\n")
        except Exception as e:
            print(f"❌ Error with format {fmt}: {str(e)}\n")
        
        # Cleanup between tests
        try:
            from backend.tools.browser_tools import StagehandManager
            import asyncio
            
            loop = StagehandManager.get_or_create_loop()
            if not loop.is_closed():
                loop.run_until_complete(StagehandManager.cleanup())
        except:
            pass


if __name__ == "__main__":
    # Run main flow
    main()
    
    # Uncomment to test different formats
    # test_different_formats()