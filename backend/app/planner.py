
import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

from .schemas import TestAction

load_dotenv()

ALLOWED = {
    "click_text",
    "fill_label",
    "assert_text",
    "scroll_page",
    "wait"
}

SYSTEM_PROMPT = """
You are an expert website QA test planner.

Convert the user's testing goal into meaningful browser actions.
Return ONLY a valid JSON array.

Each item must contain:
{
    "action": "assert_text",
    "text": "Projects",
    "value": "",
    "description": "Verify that the Projects section is visible"
}

Allowed actions:
- assert_text: Check meaningful visible page text.
- scroll_page: Scroll down. Use text="down".
- click_text: Click a visible button or link.
- fill_label: Fill an accessible input using its label or placeholder.
- wait: Wait briefly for animations.

Rules:
- Never split the user's instruction into individual words.
- Never test generic words like "complete", "basic", or "website".
- Generate meaningful QA scenarios.
- For portfolios, check hero, About, Skills, Projects and Contact.
- Use scrolling before checking sections below the homepage.
- Keep actions within the requested maximum.
- Never perform payments or destructive actions.
- Return JSON only.
"""


def fallback_plan(goal: str, max_steps: int) -> list[TestAction]:
    """
    Basic fallback plan when Gemini is unavailable.
    """

    goal_lower = goal.lower()
    actions = []

    actions.append(
        TestAction(
            action="assert_text",
            text="",
            description="Verify that the website homepage loads"
        )
    )

    sections = [
        ("about", "About"),
        ("skill", "Skills"),
        ("project", "Projects"),
        ("experience", "Experience"),
        ("contact", "Contact")
    ]

    for keyword, section in sections:
        if keyword in goal_lower:
            actions.append(
                TestAction(
                    action="scroll_page",
                    text="down",
                    description=f"Scroll to locate the {section} section"
                )
            )
            actions.append(
                TestAction(
                    action="assert_text",
                    text=section,
                    description=f"Verify the {section} section is visible"
                )
            )

        if len(actions) >= max_steps:
            break

    if len(actions) == 1:
        actions.append(
            TestAction(
                action="assert_text",
                text="",
                description="Verify the homepage is accessible"
            )
        )

    return actions[:max_steps]


def make_plan(url: str, goal: str, max_steps: int) -> list[TestAction]:

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        print("Gemini API key missing. Using fallback planner.")
        return fallback_plan(goal, max_steps)

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=model,
            contents=f"""
Website URL: {url}

Testing goal:
{goal}

Maximum actions: {max_steps}

Generate a logical sequence of browser testing actions.
""",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                response_mime_type="application/json",
                temperature=0.1
            )
        )

        raw = json.loads(response.text)

        if not isinstance(raw, list):
            raise ValueError("Gemini did not return a JSON list.")

        actions = []

        for item in raw[:max_steps]:
            if not isinstance(item, dict):
                continue

            if item.get("action") not in ALLOWED:
                continue

            actions.append(TestAction(**item))

        if not actions:
            raise ValueError("Gemini returned no valid actions.")

        print("Planner: Gemini generated the test plan.")
        return actions

    except Exception as exc:
        print(f"Gemini planner unavailable: {exc}")
        print("Planner: Switching to fallback test plan.")

        return fallback_plan(goal, max_steps)
