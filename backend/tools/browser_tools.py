# backend/tools/browser_tools.py

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type
import asyncio
import os
import nest_asyncio

# Allow nested event loops
nest_asyncio.apply()


class StagehandManager:
    """Manages Stagehand instance configuration."""
    
    _stagehand = None
    _loop = None
    
    @classmethod
    def get_or_create_loop(cls):
        """Get or create the event loop."""
        if cls._loop is None or cls._loop.is_closed():
            try:
                cls._loop = asyncio.get_event_loop()
            except RuntimeError:
                cls._loop = asyncio.new_event_loop()
                asyncio.set_event_loop(cls._loop)
        return cls._loop
    
    @classmethod
    async def get_stagehand(cls):
        """Get or create a Stagehand instance."""
        if cls._stagehand is None:
            from stagehand import Stagehand, StagehandConfig
            
            env = os.getenv("STAGEHAND_ENV", "LOCAL")
            if env not in ["LOCAL", "BROWSERBASE"]:
                env = "LOCAL"
            
            headless = os.getenv("STAGEHAND_HEADLESS", "false").lower() == "true"
            
            # Create config
            config = StagehandConfig(
                env=env,
                headless=headless,
                model_api_key=os.getenv("OPENAI_API_KEY"),
            )
            
            cls._stagehand = Stagehand(config)
            # Initialize the stagehand instance
            await cls._stagehand.init()
            print(f"✅ Stagehand initialized in {env} mode")
        
        return cls._stagehand
    
    @classmethod
    def run_async(cls, coro):
        """Run an async coroutine in the managed event loop."""
        loop = cls.get_or_create_loop()
        if loop.is_running():
            # If loop is already running, create a task
            return loop.create_task(coro)
        else:
            # If loop is not running, run until complete
            return loop.run_until_complete(coro)
    
    @classmethod
    async def cleanup(cls):
        """Cleanup Stagehand instance."""
        if cls._stagehand is not None:
            await cls._stagehand.close()
            cls._stagehand = None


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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                await page.goto(url, wait_until="domcontentloaded")
                await asyncio.sleep(1)
                return f"Successfully navigated to {url}"
            
            return StagehandManager.run_async(navigate())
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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                result = await page.act(f"click on {element_description}")
                await asyncio.sleep(0.5)
                return f"Successfully clicked: {element_description}\nResult: {result}"
            
            return StagehandManager.run_async(click())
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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                result = await page.extract(instruction)
                return str(result)
            
            return StagehandManager.run_async(extract())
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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                result = await page.act(f"type '{text}' into {element_description}")
                await asyncio.sleep(0.5)
                return f"Successfully typed '{text}' into {element_description}\nResult: {result}"
            
            return StagehandManager.run_async(type_text())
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
    description: str = "Observes the page to find elements or understand page structure. Returns selector information."
    args_schema: Type[BaseModel] = ObserveToolInput

    def _run(self, instruction: str = "describe what you see on the page") -> str:
        """Observe the current page."""
        try:
            async def observe():
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                result = await page.observe(instruction)
                return str(result)
            
            return StagehandManager.run_async(observe())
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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                await page.screenshot(path=filename, full_page=True)
                return f"Screenshot saved as {filename}"
            
            return StagehandManager.run_async(screenshot())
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
                stagehand = await StagehandManager.get_stagehand()
                page = stagehand.page
                if page is None:
                    return "Error: Browser page is not initialized"
                await page.keyboard.press(key)
                await asyncio.sleep(0.5)
                return f"Successfully pressed key: {key}"
            
            return StagehandManager.run_async(press_key())
        except Exception as e:
            return f"Error pressing key '{key}': {str(e)}"