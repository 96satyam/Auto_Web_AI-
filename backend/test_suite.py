import traceback
from dotenv import load_dotenv
from backend.workflows.crew import AutomationCrew

# Load environment variables
load_dotenv()

# --- DEFINE YOUR TEST CASES HERE ---
# Each test case is a dictionary with a name, objective, and desired output format.
test_cases = [
    {
        "name": "GitHub Top Python Repos",
        "objective": "Find the top 3 Python repositories on GitHub trending today. List their names, authors, and star counts.",
        "output_format": "markdown"
    },
    {
        "name": "OpenAI GPT-4o Pricing",
        "objective": "Navigate to the OpenAI pricing page and extract the pricing for the 'gpt-4o' model, specifically for input and output tokens.",
        "output_format": "json"
    },
    {
        "name": "HackerNews Top 5 Headlines",
        "objective": "Go to the HackerNews homepage (news.ycombinator.com) and list the titles of the top 5 articles.",
        "output_format": "summary"
    }
]

def main():
    """
    Main function to run the test suite.
    """
    for i, case in enumerate(test_cases):
        print("="*80)
        print(f"🚀 EXECUTING TEST CASE #{i+1}: {case['name']}")
        print("="*80)
        print(f"📋 Objective: {case['objective']}")
        print(f"📊 Output Format: {case['output_format']}")
        print("---")

        try:
            # Instantiate and run the crew for the current test case
            automation_crew = AutomationCrew(case['objective'], case['output_format'])
            result = automation_crew.run()

            print("\n--- ✅ TEST SUCCEEDED ---")
            print(f"Final Result for '{case['name']}':")
            print(result)

        except Exception as e:
            print(f"\n--- ❌ TEST FAILED: {case['name']} ---")
            print(f"An error occurred: {e}")
            print("Traceback:")
            traceback.print_exc()

        print("\n" * 2)

if __name__ == "__main__":
    main()