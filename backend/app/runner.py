import time
from pathlib import Path

from playwright.async_api import (
    async_playwright,
    TimeoutError as PlaywrightTimeoutError
)

from .schemas import TestAction, TestStepResult


SCREENSHOT_DIR = (
    Path(__file__).resolve().parent.parent / "screenshots"
)

SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


async def run_plan(url: str, plan: list[TestAction]):

    results = []
    screenshot_url = None
    start = time.perf_counter()

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            slow_mo=0
        )

        try:
            page = await browser.new_page(
                viewport={
                    "width": 1440,
                    "height": 900
                }
            )

            try:
                # Open website
                await page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=45000
                )

                await page.wait_for_timeout(2000)

                # Execute generated test actions
                for index, item in enumerate(plan, start=1):

                    status = "passed"
                    details = ""

                    try:

                        # 1. ASSERT TEXT
                        if item.action == "assert_text":

                            if not item.text.strip():

                                body_text = await page.locator(
                                    "body"
                                ).inner_text()

                                if body_text.strip():
                                    details = (
                                        "Homepage loaded and contains "
                                        "visible page content."
                                    )
                                else:
                                    raise Exception(
                                        "Homepage contains no visible text."
                                    )

                            else:
                                locator = page.get_by_text(
                                    item.text,
                                    exact=False
                                ).first

                                await locator.wait_for(
                                    state="visible",
                                    timeout=10000
                                )

                                details = (
                                    f"Successfully found visible text: "
                                    f"{item.text}"
                                )

                        # 2. SCROLL PAGE
                        elif item.action == "scroll_page":

                            previous_position = await page.evaluate(
                                "window.scrollY"
                            )

                            await page.evaluate("""
                                window.scrollBy({
                                    top: window.innerHeight * 0.8,
                                    behavior: 'smooth'
                                });
                            """)

                            await page.wait_for_timeout(1500)

                            current_position = await page.evaluate(
                                "window.scrollY"
                            )

                            if current_position > previous_position:
                                details = (
                                    "Successfully scrolled to the next "
                                    "visible page area."
                                )
                            else:
                                details = (
                                    "Scroll action executed. "
                                    "Page may already be at the bottom."
                                )

                        # 3. CLICK TEXT
                        elif item.action == "click_text":

                            locator = (
                                page.get_by_role(
                                    "button",
                                    name=item.text,
                                    exact=False
                                ).or_(
                                    page.get_by_role(
                                        "link",
                                        name=item.text,
                                        exact=False
                                    )
                                )
                            )

                            await locator.first.click(
                                timeout=10000
                            )

                            await page.wait_for_timeout(800)

                            details = (
                                f"Successfully clicked: {item.text}"
                            )

                        # 4. FILL INPUT
                        elif item.action == "fill_label":

                            locator = (
                                page.get_by_label(
                                    item.text,
                                    exact=False
                                ).or_(
                                    page.get_by_placeholder(
                                        item.text,
                                        exact=False
                                    )
                                )
                            )

                            await locator.first.fill(
                                item.value,
                                timeout=10000
                            )

                            details = (
                                f"Successfully filled: {item.text}"
                            )

                        # 5. WAIT
                        elif item.action == "wait":

                            await page.wait_for_timeout(1500)

                            details = "Wait completed successfully."

                        else:

                            status = "failed"
                            details = (
                                f"Unsupported action: {item.action}"
                            )

                    except PlaywrightTimeoutError:

                        status = "failed"

                        details = (
                            f"Element not found or not visible: "
                            f"{item.text}"
                        )

                    except Exception as exc:

                        status = "failed"
                        details = str(exc)[:300]

                    # Capture screenshot when a test fails
                    if status == "failed":

                        filename = (
                            f"failure_{int(time.time())}_{index}.png"
                        )

                        try:
                            await page.screenshot(
                                path=str(
                                    SCREENSHOT_DIR / filename
                                ),
                                full_page=True
                            )

                            screenshot_url = (
                                f"/screenshots/{filename}"
                            )

                        except Exception as screenshot_error:

                            print(
                                "Screenshot error:",
                                screenshot_error
                            )

                    # Store test result
                    results.append(
                        TestStepResult(
                            step=index,
                            action=item.action,
                            description=item.description,
                            status=status,
                            details=details
                        )
                    )

            except Exception as exc:

                results.append(
                    TestStepResult(
                        step=len(results) + 1,
                        action="navigate",
                        description="Open target website",
                        status="failed",
                        details=str(exc)[:300]
                    )
                )

        finally:
            await browser.close()

    duration = round(
        time.perf_counter() - start,
        2
    )

    return results, screenshot_url, duration