# Contributing

MatViet is a solo graduation project, but every change still goes through a pull request and green CI, so the history shows what changed and why.

## Rules

- **Worklog:** a pull request that ships a feature, a decision or an important fix adds one row to `WORKLOG.md` under today's date; follow-ups, tests and docs upkeep add none.
  The Time column stays "-" unless hours are known.
- **Decisions:** a change of stack, scope or data needs an ADR in `WORKLOG.md`, in the same pull request.
- **Sources:** never invent quotes, survey results, measurements or dataset facts; mark anything unverified "(guess)" and link every sourced number.
- **Docs and code:** when a document and the code disagree, trust the code and fix the document.
- **One rule, one place; a limit defined once:** see `CLAUDE.md`.
- **Secrets:** keys live only in `.env`, which is gitignored; `.env.example` holds placeholders, and a test checks it matches `src/config.py`.
  A key that was ever committed counts as leaked and must be rotated.
- **Images and privacy:** photos never go into git. A participant's photo is kept only with their written consent and never shows a face or a document.
- **Language:** text users hear or read is Vietnamese; code, comments and logs are English.

## Git procedure

1. Start from the latest `develop`: `git fetch origin`, then `git switch -c feature/<name> origin/develop`.
2. Commit with `type(scope): what`, for example `feat(dates): read Vietnamese day-first expiry dates`.
3. Push the feature branch only: `git push -u origin feature/<name>`.
4. Open the pull request into `develop`: `gh pr create --base develop`.
   The title uses `type(scope): what`, because the squash merge turns it into the commit message.
5. Review your own diff against the pull request checklist, wait for green CI, then squash:
   `gh pr merge <n> --squash --delete-branch`.
6. Clean up: `git switch develop`, `git pull`, `git fetch origin --prune`, `git branch -D feature/<name>`.
7. At each milestone, `develop` goes into `main` by one pull request with a merge commit (`gh pr merge <n> --merge`); never squash `develop` into `main`.

## Commands

| Make target | Without make (PowerShell or bash) | What it does |
| --- | --- | --- |
| `make install` | `python -m pip install -r requirements.txt` | Install the dependencies into the active venv |
| `make run` | `uvicorn --factory src.main:create_app --reload --port 8000` | The API on <http://localhost:8000>, docs at `/docs` |
| `make test` | `pytest -q` | The tests |
| `make lint` | `ruff check .` then `ruff format --check .` | Lint and formatting check |
| `make format` | `ruff format .` then `ruff check --fix .` | Format and fix what ruff can |
| `make check` | lint, then test | What CI runs |
| - | `python -m pip install -r requirements-ocr.txt` | PaddleOCR, large; only needed for `probe ocr` |
| - | `python -m scripts.probe manifest` | List new probe photos and show which labels are missing |
| - | `python -m scripts.probe gemini --limit 2` | Real, paid Gemini calls; drop `--limit` for every photo |
| - | `python -m scripts.probe ocr`, then `python -m scripts.probe report` | OCR on the same photos, then the tables |
