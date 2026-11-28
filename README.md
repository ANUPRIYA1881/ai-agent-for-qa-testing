# AI Website QA Agent (MVP)

An AI-assisted website QA tool. It turns a testing goal into a small structured plan, runs supported actions with Playwright, and returns step results plus a screenshot on failure.

## Current MVP scope
- React + Vite dashboard
- FastAPI backend
- Gemini planner (optional API key); deterministic fallback when key is absent/unavailable
- Playwright Chromium runner
- Supported actions: `assert_text`, `click_text`, `fill_label`, `wait`
- Screenshot evidence for a failed step

## Important limitations
This is an early prototype, not a production-safe autonomous browser. It does not yet handle authentication workflows, multi-page state recovery, visual regression, CAPTCHA, or robust selector healing. Test only websites you own or have permission to assess. Keep the runner local while developing.

## Requirements
- Python 3.10+
- Node.js 20+
- Chromium installed through Playwright

## Start backend (Windows PowerShell)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
Copy-Item .env.example .env
# Add GEMINI_API_KEY to backend/.env to enable Gemini planning
uvicorn app.main:app --reload
```
API docs: http://127.0.0.1:8000/docs

## Start frontend (new terminal)
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open the Vite URL shown in terminal (normally http://localhost:5173).

## Example test goal
`Check that the page loads and the main heading is visible.`

## Next engineering steps
1. Add a persistent run history table (Supabase/PostgreSQL).
2. Add test-plan schema validation and human approval before browser execution.
3. Capture console errors and failed network requests.
4. Build a known-bug benchmark and measure precision/recall and false positives.
5. Add safe per-action timeouts, job cancellation, and isolated browser contexts.
