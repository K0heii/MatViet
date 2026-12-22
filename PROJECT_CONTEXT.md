# PROJECT_CONTEXT.md

Where the project stands, for a person or an agent starting a session.
When the stage or the stack changes, update this file first.

- **Project:** MatViet, a graduation project (DATN) by An, solo, about 12 weeks.
- **Stage:** G1 (chốt đề), week 1, conditional go; condition A (need) is met by 10 interviews, condition B (existing tools still fail) is not measured yet; the go or no-go decision is due 03/01/2027 (`docs/brief.md` section 6). The plan and the milestones are in `docs/project/plan.md`.
- **Read next:** `docs/prd.md` (what MatViet does and how it is measured), `docs/project/plan.md`, `WORKLOG.md` (decisions and log), `docs/research/`.
- **Stack** (ADR-002): Python 3.11, FastAPI, pip with `requirements.txt`, ruff, pytest, GitHub Actions.
  Planned, not built yet (ADR-004, ADR-006): two equal modes, expiry dates and banknotes; Gemini as the VLM; PaddleOCR and VietOCR with a date parser as the second source for dates, a fine-tuned banknote model for money; a React and Vite web app with two buttons and the camera.

## What not to trust

- The code is the app shell, `/health` and the week-2 probe (`scripts/probe.py`); the API does not call a model yet.
- `src/vlm.py` calls Gemini through OpenRouter and was only tested with fake replies, never yet with a real answer.
- PaddleOCR reads digits well but drops toned Vietnamese letters ("Hạn sử dụng" becomes "Hn s dng"), seen on drawn text, not on photos.
- Every metric target in `docs/prd.md` is a guess until the week-2 probe of Gemini and OCR.
- The interviews were written down from memory: cite the point, never as a word-for-word quote.
- That Gemini reads bad photos better than OCR is a guess (`docs/research/gemini-evaluation.md`), and so is Vietnamese support in Guided Vision.
- ViFoodLabel images are CC BY-NC 4.0; only about 94 of its 600 labels carry a numeric date (`docs/research/open-questions.md`).
- The power figures in `docs/research/gemini-evaluation.md` rest on guessed rates; replace them with dev-set numbers in week 7.
- The rules on photographing Vietnamese money (Decree 87/2023/NĐ-CP) were read from a repost, not the signed text; banknote photos are never published.
