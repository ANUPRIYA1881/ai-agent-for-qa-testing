import sys
import asyncio
import uvicorn

# Use Windows Proactor event loop for subprocess support
if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )

from app.main import app

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        loop="none",
        reload=False
    )