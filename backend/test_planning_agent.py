import os
from dotenv import load_dotenv
from crewai import Crew
from backend.agents.planning_agent import PlanningAgents # Absolute import

# Load environment variables from the root .env file
load_dotenv() 

def main():
    print("--- Testing Planning Agent ---")

    # The user's high-level objective
    user_objective = "Find the top 3 trending Python repositories on GitHub and list their names and star counts."

    # Instantiate the agents and tasks
    agents = PlanningAgents()
    planner = agents.planning_agent()
    task = agents.planning_task(planner, user_objective)

    # Create and run the crew
    crew = Crew(
        agents=[planner],
        tasks=[task],
        verbose=True
    )

    # Execute the task and get the result
    result = crew.kickoff()

    print("\n--- Planning Agent Result ---")
    print(result)
    print(f"\nType of result: {type(result)}")

if __name__ == "__main__":
    main()