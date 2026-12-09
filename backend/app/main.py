from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from urllib.parse import urlparse
import ipaddress
import socket

from .schemas import TestRequest, TestRunResponse
from .planner import make_plan
from .runner import run_plan


app = FastAPI(
    title="AI Website QA Agent",
    version="0.1.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://ai-agent-for-qa-testing.onrender.com"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.mount(
    "/screenshots",
    StaticFiles(
        directory=str(
            __import__("pathlib").Path(__file__).resolve().parent.parent
            / "screenshots"
        )
    ),
    name="screenshots"
)


def validate_target(url: str):
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid http or https URL"
        )

    if parsed.username or parsed.password:
        raise HTTPException(
            status_code=400,
            detail="URLs containing credentials are not allowed"
        )

    hostname = parsed.hostname.lower()

    if hostname not in {"localhost", "127.0.0.1", "::1"}:
        try:
            addresses = socket.getaddrinfo(hostname, None)

            for item in addresses:
                ip = ipaddress.ip_address(item[4][0])

                if (
                    ip.is_private
                    or ip.is_loopback
                    or ip.is_link_local
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Private network targets are blocked"
                    )

        except socket.gaierror:
            raise HTTPException(
                status_code=400,
                detail="Could not resolve website hostname"
            )


@app.get("/")
def root():
    return {
        "message": "AI Website QA Agent API",
        "docs": "/docs"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/test-run", response_model=TestRunResponse)
async def test_run(payload: TestRequest):

    url = str(payload.url)

    validate_target(url)

    plan = make_plan(
        url,
        payload.goal,
        payload.max_steps
    )

    if not plan:
        raise HTTPException(
            status_code=422,
            detail="AI planner could not produce valid test steps"
        )

    results, screenshot_url, duration = await run_plan(
        url,
        plan
    )

    return TestRunResponse(
        url=url,
        plan=plan,
        results=results,
        screenshot_url=screenshot_url,
        duration_seconds=duration
    )