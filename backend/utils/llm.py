import os
import logging
from openai import OpenAI
import tiktoken
from tenacity import retry, stop_after_attempt, wait_exponential

# --- Basic Configuration ---
# Set up a logger for this module. A logger is a professional way to record
# events, errors, and other important information during the program's execution.
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- Model Configuration ---
# A dictionary to hold the cost per 1000 tokens for different models.
# This is crucial for our cost tracking feature.
MODEL_COSTS = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 5.00, "output": 15.00},
}

class LLM:
    """
    A wrapper class for the OpenAI API client.
    
    This class simplifies interactions with the OpenAI API by handling
    client initialization, token counting, cost tracking, and resilient
    API calls with exponential backoff.
    """
    def __init__(self, model="gpt-4o-mini"):
        """
        Initializes the LLM wrapper.
        
        Args:
            model (str): The name of the OpenAI model to use.
        """
        # Load the API key from the .env file
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not found.")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.total_cost = 0.0

    def _get_token_count(self, text: str) -> int:
        """Helper function to count tokens in a given text."""
        try:
            # Get the encoding for the specified model
            encoding = tiktoken.encoding_for_model(self.model)
        except KeyError:
            # If the model is not found, use a default encoding
            encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))

    def _update_cost(self, prompt_tokens: int, completion_tokens: int):
        """Helper function to calculate and update the total cost."""
        if self.model in MODEL_COSTS:
            cost_info = MODEL_COSTS[self.model]
            cost = ((prompt_tokens / 1000) * cost_info["input"]) + \
                   ((completion_tokens / 1000) * cost_info["output"])
            self.total_cost += cost
            logging.info(f"API Call Cost: ${cost:.6f} | Total Cost: ${self.total_cost:.6f}")
        else:
            logging.warning(f"Cost information for model '{self.model}' is not available.")

    # The @retry decorator from the 'tenacity' library.
    # This will automatically retry the 'invoke' method if it fails.
    @retry(
        # wait_exponential defines the waiting strategy between retries.
        # It will wait 2s, then 4s, then 8s, etc. (multiplier=2)
        # with a minimum wait of 1 second and a maximum of 60 seconds.
        wait=wait_exponential(multiplier=1, min=1, max=60),
        # stop_after_attempt(3) means it will give up after 3 failed attempts.
        stop=stop_after_attempt(3)
    )
    def invoke(self, prompt: str) -> str:
        """
        Sends a prompt to the LLM and gets a response.
        Handles token counting, cost tracking, and retries.
        
        Args:
            prompt (str): The prompt to send to the LLM.
            
        Returns:
            str: The content of the LLM's response.
        """
        try:
            logging.info(f"Invoking model {self.model}...")
            prompt_tokens = self._get_token_count(prompt)
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            
            completion_text = response.choices[0].message.content
            completion_tokens = self._get_token_count(completion_text)
            
            self._update_cost(prompt_tokens, completion_tokens)
            
            return completion_text
        
        except Exception as e:
            logging.error(f"An error occurred during API invocation: {e}")
            # Reraising the exception is important so that the @retry decorator
            # knows the function failed and should be retried.
            raise

    def stream(self, prompt: str):
        """
        Streams a response from the LLM token by token.
        
        This is a generator function that yields chunks of the response
        as they are received. This provides a much better user experience
        for real-time applications.
        
        Args:
            prompt (str): The prompt to send to the LLM.
            
        Yields:
            str: Chunks of the response content.
        """
        try:
            logging.info(f"Streaming from model {self.model}...")
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                stream=True,
            )
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        except Exception as e:
            logging.error(f"An error occurred during API streaming: {e}")
            raise