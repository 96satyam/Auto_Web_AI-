from dotenv import load_dotenv
from utils.llm import LLM

# Load environment variables from .env file
# The '../.env' path goes up one directory from 'backend' to the root
load_dotenv(dotenv_path='../.env')

def main():
    # Initialize our LLM wrapper
    llm_client = LLM(model="gpt-4o-mini")

    # --- Test the invoke method ---
    print("--- Testing Invoke Method ---")
    prompt = "What is the capital of France?"
    response = llm_client.invoke(prompt)
    print(f"Prompt: {prompt}")
    print(f"Response: {response}")
    print("-" * 20)

    # --- Test the stream method ---
    print("\n--- Testing Stream Method ---")
    stream_prompt = "Write a short 3-line poem about robots."
    print(f"Streaming prompt: {stream_prompt}")
    full_response = ""
    for chunk in llm_client.stream(stream_prompt):
        print(chunk, end="", flush=True)
        full_response += chunk
    print("\n" + "-" * 20)

if __name__ == "__main__":
    main()