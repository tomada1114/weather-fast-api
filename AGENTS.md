# Repository Guidelines

## Project Structure & Module Organization
- `app/` houses FastAPI code: `main.py` bootstraps the app, `routers/` defines endpoints, `services/` wraps OpenWeatherMap calls, `schemas/` stores Pydantic models, and `errors.py` centralizes exception handling.
- `tests/` mirrors runtime modules (`test_weather.py`, `test_forecast.py`) and uses pytest fixtures via `conftest.py`.
- Root docs: `requirements.md` (requirements), `design.md` (Step-by-step architecture), `task.md` (progress tracker), `README.md` (developer setup).

## Build, Test, and Development Commands
- `python3 -m venv myvenv && source myvenv/bin/activate` — prepare the virtual environment.
- `pip install -r requirements.txt` — install runtime and test dependencies.
- `uvicorn app.main:app --reload` — launch the dev server with auto-reload.
- `pytest` — execute the full test suite with httpx mocks.

## Coding Style & Naming Conventions
- Follow PEP 8 with 4-space indentation; prefer descriptive snake_case for functions/variables and CamelCase for Pydantic models.
- Group FastAPI routers by domain inside `app/routers`; service helpers live in `app/services` with `fetch_*` verbs.
- Use `ruff` or `black` if added later; avoid `@app.on_event` unless justified—prefer lifespan context managers per `design.md`.

## Testing Guidelines
- Use pytest with `httpx.MockTransport` to isolate external API calls; never hit OpenWeatherMap in CI.
- Name tests `test_<feature>_<scenario>` and keep fixtures reusable in `conftest.py`.
- Ensure new endpoints cover success, validation error, and external API failure paths; align with Step-specific acceptance criteria in `design.md`.

## Commit & Pull Request Guidelines
- Adopt Conventional Commits (e.g., `feat: add forecast endpoint`, `fix: handle invalid city error`).
- Keep commits focused on single concerns and include updated tests/docs.
- Pull requests must: reference the relevant Step in `task.md`, summarize behavior changes, list test evidence (`pytest` output, manual endpoint checks), and note any follow-up tasks.

## Security & Configuration Tips
- Store `OPENWEATHERMAP_API_KEY` in `.env` and load via `app/config.py`; never commit secrets.
- Enforce reasonable HTTP timeouts when expanding the service layer and monitor rate limits during manual testing.
