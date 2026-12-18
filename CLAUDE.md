# CLAUDE.md - MatViet

MatViet is a Vietnamese camera assistant for blind and low-vision users: it reads banknotes, expiry dates and product labels, and says "tôi không chắc" with a retake hint instead of guessing.
Graduation project (DATN) by An, solo. Other AI tools read `AGENTS.md`, which points here.
`PROJECT_CONTEXT.md` has the stage, the stack and what not to trust.

## Rules

- Never invent interview quotes, survey results, measurements or dataset facts; mark anything unverified "(guess)" and link every sourced number.
- The Time column in `WORKLOG.md` stays "-" unless An gives hours.
- Text a user hears or reads is Vietnamese; code, comments and logs are English.
- Never commit photos, faces, ID documents or personal data. Images live outside git (`data/` is ignored); eval sets in git hold manifests only (file name, SHA-256, labels).
- The models only suggest: an answer about money or an expiry date is spoken only when the VLM and the specialist module agree; anything else is "không chắc".
- One rule, one place: a rule two code paths obey lives in one function both call. A limit or threshold is a constant in `src/schemas/` (or a setting in `src/config.py`), never a repeated literal.
- Read the clock only through `src/clock.py`; ruff bans the direct calls.
- No real model call in `tests/` or CI: every model gets a fake.

## Working with An

- Answer in Vietnamese (technical terms, code and paths in English). No em-dashes in replies or documents.
- An runs git: stop before `git add`, `commit` or `push` and give the exact commands.
- Branch from `develop`; `CONTRIBUTING.md` has the procedure.
