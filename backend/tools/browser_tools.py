# backend/tools/browser_tools.py

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type, Optional
import asyncio
import os


class StagehandManager:
    """Manages Stagehand instance configuration."""
    
    @staticmethod
    def get_stagehand_config():
        """Get Stagehand configuration from environment."""
        # Stagehand only accepts 'LOCAL' or 'BROWSERBASE' for env
        env = os.getenv("STAGEHAND_ENV", "LOCAL")
        if env not in ["LOCAL", "BROWSERBASE"]:
            env = "LOCAL"  # Default to LOCAL if invalid value
        
        return {
            "env": env,
            "api_key": os.getenv("STAGEHAND_API_KEY"),
            "headless": os.getenv("STAGEHAND_HEADLESS", "false").lower() == "true"
        }


# Shared Stagehand session manager
_stagehand_instance = None


async def get_stagehand():
    """Get or create a Stagehand instance."""
    global _stagehand_instance
    if _stagehand_instance is None:
        from stagehand import Stagehand
        config = StagehandManager.get_stagehand_config()
        _stagehand_instance = Stagehand(
            env=config["env"],
            headless=config["headless"]
        )
        await _stagehand_instance.__aenter__()
    return _stagehand_instance


async def cleanup_stagehand():
    """Cleanup Stagehand instance."""
    global _stagehand_instance
    if _stagehand_instance is not None:
        await _stagehand_instance.__aexit__(None, None, None)
        _stagehand_instance = None


class NavigateToolInput(BaseModel):
    """Input schema for NavigateTool."""
    url: str = Field(..., description="The URL to navigate to")


class NavigateTool(BaseTool):
    name: str = "Navigate to URL"
    description: str = "Navigates the browser to a specified URL."
    args_schema: Type[BaseModel] = NavigateToolInput

    def _run(self, url: str) -> str:
        """Navigate to the specified URL."""
        try:
            async def navigate():
                stagehand = await get_stagehand()
                page = stagehand.page
                await page.goto(url, wait_until="domcontentloaded")
                return f"Successfully navigated to {url}"
            
            return asyncio.run(navigate())
        except Exception as e:
            return f"Error navigating to {url}: {str(e)}"


class ClickToolInput(BaseModel):
    """Input schema for ClickTool."""
    element_description: str = Field(
        ..., 
        description="Natural language description of the element to click (e.g., 'the search button', 'login link')"
    )


class ClickTool(BaseTool):
    name: str = "Click Element"
    description: str = "Clicks on an element on the page using a natural language description."
    args_schema: Type[BaseModel] = ClickToolInput

    def _run(self, element_description: str) -> str:
        """Click the specified element."""
        try:
            async def click():
                stagehand = await get_stagehand()
                await stagehand.act(f"click on {element_description}")
                return f"Successfully clicked: {element_description}"
            
            return asyncio.run(click())
        except Exception as e:
            return f"Error clicking element '{element_description}': {str(e)}"


class ExtractToolInput(BaseModel):
    """Input schema for ExtractTool."""
    instruction: str = Field(
        ..., 
        description="Description of what information to extract (e.g., 'all article titles', 'the price')"
    )


class ExtractTool(BaseTool):
    name: str = "Extract Information"
    description: str = "Extracts specific information from the current page using natural language instructions."
    args_schema: Type[BaseModel] = ExtractToolInput

    def _run(self, instruction: str) -> str:
        """Extract information based on the instruction."""
        try:
            async def extract():
                stagehand = await get_stagehand()
                result = await stagehand.extract(instruction)
                return str(result)
            
            return asyncio.run(extract())
        except Exception as e:
            return f"Error extracting information: {str(e)}"


class TypeToolInput(BaseModel):
    """Input schema for TypeTool."""
    element_description: str = Field(
        ..., 
        description="Description of the input field (e.g., 'search box', 'email field')"
    )
    text: str = Field(..., description="Text to type into the field")


class TypeTool(BaseTool):
    name: str = "Type Text"
    description: str = "Types text into a specified input field using natural language description."
    args_schema: Type[BaseModel] = TypeToolInput

    def _run(self, element_description: str, text: str) -> str:
        """Type text into the specified element."""
        try:
            async def type_text():
                stagehand = await get_stagehand()
                await stagehand.act(f"type '{text}' into {element_description}")
                # Small delay to ensure text is entered
                await asyncio.sleep(0.5)
                return f"Successfully typed '{text}' into {element_description}"
            
            return asyncio.run(type_text())
        except Exception as e:
            return f"Error typing into '{element_description}': {str(e)}"


class ObserveToolInput(BaseModel):
    """Input schema for ObserveTool."""
    instruction: str = Field(
        default="describe what you see on the page",
        description="What to observe on the page"
    )


class ObserveTool(BaseTool):
    name: str = "Observe Page"
    description: str = "Observes the current page and returns information about visible elements and content."
    args_schema: Type[BaseModel] = ObserveToolInput

    def _run(self, instruction: str = "describe what you see on the page") -> str:
        """Observe the current page."""
        try:
            async def observe():
                stagehand = await get_stagehand()
                result = await stagehand.observe(instruction)
                return str(result)
            
            return asyncio.run(observe())
        except Exception as e:
            return f"Error observing page: {str(e)}"


class ScreenshotToolInput(BaseModel):
    """Input schema for ScreenshotTool."""
    filename: str = Field(
        default="screenshot.png",
        description="Filename for the screenshot (including path)"
    )


class ScreenshotTool(BaseTool):
    name: str = "Take Screenshot"
    description: str = "Takes a screenshot of the current browser view."
    args_schema: Type[BaseModel] = ScreenshotToolInput

    def _run(self, filename: str = "screenshot.png") -> str:
        """Take a screenshot and save it."""
        try:
            async def screenshot():
                stagehand = await get_stagehand()
                page = stagehand.page
                await page.screenshot(path=filename, full_page=True)
                return f"Screenshot saved as {filename}"
            
            return asyncio.run(screenshot())
        except Exception as e:
            return f"Error taking screenshot: {str(e)}"


class PressKeyToolInput(BaseModel):
    """Input schema for PressKeyTool."""
    key: str = Field(
        ..., 
        description="Key to press (e.g., 'Enter', 'Tab', 'Escape')"
    )


class PressKeyTool(BaseTool):
    name: str = "Press Key"
    description: str = "Presses a keyboard key (useful for Enter, Tab, Escape, etc.)."
    args_schema: Type[BaseModel] = PressKeyToolInput

    def _run(self, key: str) -> str:
        """Press the specified key."""
        try:
            async def press_key():
                stagehand = await get_stagehand()
                page = stagehand.page
                await page.keyboard.press(key)
                return f"Successfully pressed key: {key}"
            
            return asyncio.run(press_key())
        except Exception as e:
            return f"Error pressing key '{key}': {str(e)}"