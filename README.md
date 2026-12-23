# MatViet

Trợ lý camera tiếng Việt cho người khiếm thị: đọc hạn sử dụng và mệnh giá tiền.
Gemini đọc ảnh, một nguồn thứ hai kiểm chứng trước khi trả lời.
Khi ảnh mờ hoặc bị cắt, MatViet nói "tôi không chắc" và hướng dẫn chụp lại thay vì đoán.

Graduation project (DATN) by An. Status (21/12/2026): G1, conditional go; no model is wired in yet.

## Documents

| What | Where |
| --- | --- |
| Brief | [docs/brief.md](docs/brief.md) |
| PRD: scope, AI design, metrics, acceptance tests, risks | [docs/prd.md](docs/prd.md) |
| 12-week plan and milestones | [docs/project/plan.md](docs/project/plan.md) |
| Interviews | [docs/research/interviews.md](docs/research/interviews.md) |
| Photo recipe and labels, shared by every photo set | [docs/research/photo-recipe.md](docs/research/photo-recipe.md) |
| Trial of the existing apps | [docs/research/existing-apps.md](docs/research/existing-apps.md) |
| MatViet against Gemini, and the design review | [docs/research/gemini-evaluation.md](docs/research/gemini-evaluation.md) |
| Research: banknote photo rules, ViFoodLabel, confidence by repeated questions | [docs/research/open-questions.md](docs/research/open-questions.md) |
| Decisions (ADR) and daily log | [WORKLOG.md](WORKLOG.md) |
| Weekly journal | [JOURNAL.md](JOURNAL.md) |
| How to contribute and every command | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Run it locally

Needs Python 3.11 and git.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
pytest -q
uvicorn --factory src.main:create_app --reload --port 8000
```

On Linux or macOS, activate with `source .venv/bin/activate`, copy with `cp .env.example .env`, and `make check` runs lint and tests.
The API answers on <http://localhost:8000/health>, with its docs at `/docs`.

## Folders

```text
MatViet/
├── src/        # the API (FastAPI); models, verifier and pipeline arrive with G2
├── tests/      # pytest; no real model call, every model gets a fake
├── docs/       # brief, PRD, plan, research
├── data/       # images, never committed (gitignored)
└── .github/    # CI and the pull request template
```
