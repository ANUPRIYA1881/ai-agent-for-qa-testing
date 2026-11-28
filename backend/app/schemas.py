
from pydantic import BaseModel, Field, HttpUrl
from typing import Literal

ActionType = Literal[
    "click_text",
    "fill_label",
    "assert_text",
    "scroll_page",
    "wait"
]


class TestRequest(BaseModel):
    url: HttpUrl
    goal: str = Field(min_length=5, max_length=1500)
    max_steps: int = Field(default=8, ge=1, le=15)


class TestAction(BaseModel):
    action: ActionType
    text: str = ""
    value: str = ""
    description: str = ""


class TestStepResult(BaseModel):
    step: int
    action: str
    description: str
    status: Literal["passed", "failed", "skipped"]
    details: str = ""


class TestRunResponse(BaseModel):
    url: str
    plan: list[TestAction]
    results: list[TestStepResult]
    screenshot_url: str | None = None
    duration_seconds: float
