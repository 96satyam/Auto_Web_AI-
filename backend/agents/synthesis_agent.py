# backend/agents/synthesis_agent.py

from crewai import Agent, Task
from typing import Optional, List


class SynthesisAgents:
    """
    Encapsulates the data synthesis agent and its associated tasks.
    """

    def synthesis_specialist_agent(self) -> Agent:
        """
        Creates the Data Synthesis Specialist agent.

        Returns:
            Agent: Configured agent for data synthesis and formatting.
        """
        return Agent(
            role="Data Synthesis Specialist",
            goal=(
                "To transform raw, unstructured text into clear, structured formats "
                "such as JSON, Markdown, or summaries. Process data with precision "
                "and format exactly as requested by the user."
            ),
            backstory=(
                "You are an expert data analyst and formatter with exceptional attention "
                "to detail. You excel at identifying key information, entities, and patterns "
                "within large blocks of text. Your specialty is transforming messy, raw data "
                "into beautiful, structured formats. You are meticulous, efficient, and your "
                "outputs always conform perfectly to the requested format specifications."
            ),
            verbose=True,
            allow_delegation=False
        )

    def synthesis_task(
        self, 
        agent: Agent, 
        raw_data: str = None, 
        output_format: str = "summary"
    ) -> Task:
        """
        Creates a Task for the synthesis agent to format and structure data.

        Args:
            agent (Agent): The synthesis agent to execute the task.
            raw_data (str, optional): The raw text data to process. 
                If None, expects data from context.
            output_format (str): Desired output format 
                ('json', 'markdown', 'summary', 'structured_list').
                Defaults to 'summary'.

        Returns:
            Task: The configured synthesis task.
        """
        # Determine the data source description
        if raw_data is None:
            data_description = (
                "Analyze the data provided in the context from the previous task."
            )
        else:
            data_description = (
                "Analyze the following raw data:\n\n"
                f"--- Raw Data ---\n{raw_data}\n--- End Raw Data ---"
            )

        # Define format-specific instructions
        format_instructions = self._get_format_instructions(output_format)
        
        return Task(
            description=(
                f"{data_description}\n\n"
                f"Transform this data into the following format: **{output_format.upper()}**\n\n"
                f"{format_instructions}\n\n"
                "Guidelines:\n"
                "1. Extract all relevant information accurately\n"
                "2. Organize data logically and clearly\n"
                "3. Maintain consistency in formatting\n"
                "4. Remove any irrelevant or redundant information\n"
                "5. Ensure the output is complete and well-structured\n\n"
                "Provide the formatted output that strictly adheres to the requested format."
            ),
            agent=agent,
            expected_output=self._get_expected_output(output_format)
        )

    def _get_format_instructions(self, output_format: str) -> str:
        """
        Returns format-specific instructions based on the requested output format.

        Args:
            output_format (str): The desired output format.

        Returns:
            str: Detailed formatting instructions.
        """
        format_map = {
            'json': (
                "Create a well-structured JSON object with:\n"
                "- Clear, descriptive keys\n"
                "- Properly nested objects/arrays where appropriate\n"
                "- Consistent data types\n"
                "- No trailing commas or syntax errors\n"
                "Example structure: {\"key\": \"value\", \"items\": [{...}]}"
            ),
            'markdown': (
                "Create a clean Markdown document with:\n"
                "- Appropriate headers (## for sections)\n"
                "- Tables for structured data (| Header | Header |)\n"
                "- Bullet points or numbered lists for items\n"
                "- Bold (**text**) for emphasis where needed\n"
                "- Clear section separations"
            ),
            'summary': (
                "Create a concise summary that:\n"
                "- Captures all key points and main findings\n"
                "- Is written in clear, professional language\n"
                "- Highlights the most important information\n"
                "- Is 3-5 sentences in length\n"
                "- Flows naturally and is easy to understand"
            ),
            'structured_list': (
                "Create an organized list with:\n"
                "- Clear categorization\n"
                "- Hierarchical structure (main points → sub-points)\n"
                "- Consistent formatting\n"
                "- Numbered or bulleted items as appropriate"
            )
        }
        
        return format_map.get(
            output_format.lower(), 
            f"Format the data as {output_format} with clear structure and organization."
        )

    def _get_expected_output(self, output_format: str) -> str:
        """
        Returns the expected output description based on format.

        Args:
            output_format (str): The desired output format.

        Returns:
            str: Description of expected output.
        """
        output_map = {
            'json': (
                "A valid, well-structured JSON object with clear key-value pairs "
                "representing all entities and information found in the data. "
                "Must be parseable and follow JSON standards."
            ),
            'markdown': (
                "A clean, professionally formatted Markdown document with appropriate "
                "headers, tables, and lists. All data should be organized logically "
                "with clear section breaks and proper Markdown syntax."
            ),
            'summary': (
                "A concise, well-written summary (3-5 sentences) that captures the essence "
                "of the data, highlighting key findings and important information in "
                "clear, professional language."
            ),
            'structured_list': (
                "An organized, hierarchical list with clear categories and subcategories. "
                "Each item should be properly formatted with consistent indentation and "
                "appropriate numbering or bullets."
            )
        }
        
        return output_map.get(
            output_format.lower(),
            f"The data formatted as {output_format} with clear structure, "
            f"proper organization, and all relevant information included."
        )