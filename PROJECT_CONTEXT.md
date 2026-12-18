# PROJECT_CONTEXT.md

Where the project stands, for a person or an agent starting a session.
When the stage or the stack changes, update this file first.

- **Project:** MatViet, a graduation project (DATN) by An, solo, about 12 weeks.
- **Stage:** G1 (chốt đề), week 0, started 18/12/2026. The plan and the milestones are in `docs/project/plan.md`.
- **Read next:** `docs/prd.md` (what MatViet does and how it is measured), `docs/project/plan.md`, `WORKLOG.md` (decisions and log), `docs/research/interviews.md`.
- **Stack** (ADR-002): Python 3.11, FastAPI, pip with `requirements.txt`, ruff, pytest, GitHub Actions.
  Planned, not built yet: a VLM (Qwen2.5-VL or Vintern), Jev through OpenRouter's decisions endpoint, PaddleOCR and VietOCR, a fine-tuned banknote classifier, a React and Vite web app with the camera.

## What not to trust

- The code is only the app shell and `/health`; no model is wired in yet.
- Every metric target in `docs/prd.md` is a guess until the interviews and the week-2 Jev and VLM probe.
- Dataset facts (VizWiz labels, licences, ViVQA, OpenViVQA, EVJVQA) and the Jev `box` question are not verified yet.
