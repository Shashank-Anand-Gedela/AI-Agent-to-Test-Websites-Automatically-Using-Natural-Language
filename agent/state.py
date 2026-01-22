from typing import TypedDict, List

class AgentState(TypedDict):
    instruction: str
    actions: List[dict]  # Changed from List[str] to List[dict] for structured actions
    code: str
    result: str
    logs: List[str]
    screenshot_base64: str
    steps: List[dict] # New structured steps
    screenshots: List[str] # List of base64 screenshots
