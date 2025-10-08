from pydantic import BaseModel, Field
from typing import List

# This is the Pydantic model for a single step in the plan.
# It acts as a blueprint for the data we expect for each step.
class Step(BaseModel):
    """A single step in the automation plan."""
    action: str = Field(..., description="The specific action to perform, e.g., 'navigate', 'click', 'type', 'extract'.")
    target: str = Field(None, description="The target element for the action (e.g., a CSS selector, an XPath, or a URL). Can be None for actions like 'wait'.")
    description: str = Field(..., description="A clear, human-readable description of what this step accomplishes.")

# This is the Pydantic model for the entire plan.
# It ensures the final output is a JSON object with a single key, "steps",
# which contains a list of the Step objects defined above.
class Plan(BaseModel):
    """The complete, step-by-step automation plan."""
    steps: List[Step]