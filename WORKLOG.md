# Worklog - MatViet

Decision records (ADR) come first, then the daily log, newest day on top.
The log holds only features, decisions and important fixes: one row per task, on the day it was last worked on, at most 160 characters.

---

## ADR

Each ADR is accepted when An merges the pull request that adds it, unless it says otherwise.

### [ADR-001] Topic: a Vietnamese camera assistant for blind users that abstains when unsure (18/12/2026)

**Context**: A solo graduation project of about 12 weeks, with LLM and computer vision, a measurable novelty and a demo that works in 5 minutes.

**Options**: fraud detection for an e-wallet (too close to an existing project), receipt extraction with OCR and an LLM, scam-call detection (no public Vietnamese call audio; phones block call recording), address OCR with the 2025 province merger, and this camera assistant.

**Decision**: the camera assistant. The VLM only suggests; answers about money and expiry dates are spoken only when a specialist module agrees, and a blurry or cut-off photo gets a retake hint instead of a guess.

**Consequences**:

- (+) A measurable novelty: risk-coverage curves, dangerous errors caught, retakes needed.
- (+) Real users to pilot with, if a blind association agrees (guess, not contacted yet).
- (-) The Vietnamese test set must be photographed and labelled by hand (about 300 photos).
- (-) VizWiz is English; its questions are translated and judged against English answers.

### [ADR-002] Stack for G1: Python 3.11, FastAPI, pip and requirements.txt, GitHub Actions (18/12/2026)

**Context**: The machine has Python 3.11, git and gh, but neither uv nor make.

**Options**: uv with a lock file; pip with `requirements.txt` floors, as in P-078.

**Decision**: pip with `requirements.txt` for now; tool settings in `pyproject.toml`; CI on GitHub's hosted runner, which is free for a public repository.

**Consequences**:

- (+) No new tool to install; the same setup as P-078.
- (-) No lock file, so a model library's new release can change eval results; pin exact versions once the models are wired in, or move to uv in a new ADR.
- (-) `make` is missing on Windows; `CONTRIBUTING.md` gives every command without it.

### [ADR-003] Name: MatViet (18/12/2026)

**Decision**: the repository and the product are MatViet ("Mắt Việt").

**Consequences**:

- (-) "Mắt Việt" is also the name of an eyewear retail chain in Vietnam (guess, not checked); revisit the product name before any public launch.

### [ADR-004] Scope v2: a checking layer around Gemini for expiry dates, banknotes second (21/12/2026)

**Context**: Reading banknotes, abstaining and camera guidance already exist elsewhere (`docs/brief.md` section 3), and a small VLM as the baseline would be a weak opponent (`docs/research/gemini-evaluation.md`).

**Options**: keep the v1 scope (three question types, Jev, a small VLM); an evaluation of existing apps only; a checking layer around Gemini for two high-stakes tasks.

**Decision**: the checking layer. Gemini is the VLM in B1, B2 and B3; expiry dates lead, banknotes come second; two buttons replace free questions. Product labels, voice questions, Jev and VizWiz leave V1. The go or no-go decision is due 03/01/2027 (`docs/brief.md` section 6). This replaces the VizWiz part of ADR-001.

**Consequences**:

- (+) Answers "why not just call Gemini?" with a measurement, and drops two components.
- (+) The "at most 1% errors" target, which 200 photos cannot prove, becomes a paired comparison.
- (-) Coverage is capped by the second source; week 2 measures it and a later ADR records the choice.
- (-) Photos go to a foreign service, so the pilot needs consent and a check of the data terms.
- (-) If Gemini is already nearly error-free on hard photos, the project changes direction.

### [ADR-005] Experiment design: B3 against B2 at equal coverage, on mostly hard photos (21/12/2026)

**Context**: `docs/research/gemini-evaluation.md` section 3 found three flaws. B3 only drops answers from B1, so it can never make more errors. A held-out set one third hard has too few errors to compare. New Gemini versions may not return token probabilities.

**Options**: keep B3 against B1; compare B3 with B2 at equal coverage; enlarge the held-out set beyond 200 photos.

**Decision**: B3 against B2 at equal coverage is the main comparison and B1 is a reference. Two thirds of the held-out photos are hard. Gemini is asked 5 times per photo and every configuration is computed from those saved answers; B2's confidence is the share of matching answers. The bootstrap resamples products, not photos.

**Consequences**:

- (+) Beating B2 means the checks add something that refusing more often does not.
- (+) Re-scoring a rule costs no new Gemini call.
- (-) Expiry photos alone may still be too few (`scripts/power_check.py`): with 140, a real effect can be missed more often than found.
- (-) The overall error rate no longer resembles real life, so easy and hard photos are reported apart.
- (-) B2's five answers give only a few coverage levels, so the match with B3 is approximate.

### [ADR-006] Expiry dates and banknotes are equal main tasks (22/12/2026)

**Context**: ADR-004 made banknotes a side feature and ADR-005 gave them 60 held-out photos, too few to conclude anything. An wants both tasks in the project.

**Options**: expiry dates as the only main result; one pooled result over both tasks; two separate main results.

**Decision**: two separate main results. Each mode gets 40 probe, 100 dev and 200 held-out photos, two thirds of the held-out hard, and its own B3 against B2 comparison at the 2.5% level. The banknote mode can no longer be cut. This replaces the task order in ADR-004 and the photo counts in ADR-005.

**Consequences**:

- (+) The study shows whether a second source helps on free text, on a closed set of values, or on both.
- (+) The fine-tuned banknote model covers a possible requirement to train a model.
- (-) Twice the held-out photos, about 50 products and 50 banknotes, all taken by hand.
- (-) The stricter level needs 7 photos in favour of B3 instead of 6 (`scripts/power_check.py`).
- (-) Banknote photos stay private: Decree 87/2023/NĐ-CP limits copying images of Vietnamese money (`docs/research/open-questions.md`).

### [ADR-007] Isolate the second source, and refuse every date with two readings (22/12/2026)

**Context**: Three adversarial reviews of the PRD (the last in `docs/research/gemini-evaluation.md` section 7) found that B3 also had code rules B2 lacked, that "nearest coverage" could make a useless B3 win, and that both sources can agree on a wrong date.

**Options**: keep the design and note the limits; fix the experiment only; fix the experiment and the verifier rules.

**Decision**: fix both. B2 shares B3's photo check and code rules, and answers exactly as many photos. The main test permutes per item. A date is used only when one reading is valid. Exit codes follow one ordered list, and Gemini is not called when the second source sees nothing. The held-out size and the promise of each mode are set from the dev set. This replaces the coverage matching in ADR-005 and the fixed photo counts in ADR-006.

**Consequences**:

- (+) A win can only come from the second source and the position box it gives.
- (+) "HSD 25.12.28", a production date read as an expiry date, and an expired product now have a rule and a test.
- (-) More refusals: 2-digit years starting with 23 to 31, one-digit days, unlabelled dates, any note touching the edge.
- (-) Power depends mostly on the share of errors the second source stops; at 75% even 300 photos are too few.
- (-) Swapping OCR for another vendor's VLM is no longer an option, so weak OCR means low coverage.

### [ADR-008] Close the year-window hole and stop unreadable photos before Gemini (22/12/2026)

**Context**: A second external review (`docs/research/gemini-evaluation.md` section 8) showed that the year window of ADR-007 turned "HSD 28/05/22" into 2028, that Gemini's output lacked the label the code rules need, and that photos of ID papers could reach Gemini.

**Options**: drop the year window (refuses about 97% of 2-digit-year dates); keep a wide window and never accept a leading 2-digit year (about 47%); accept only 4-digit years.

**Decision**: the wide window, 10 years back. A 2-digit year "20" is always unsure. Both sources return the raw label and one function maps it to the date kind. Unlabelled dates, other currencies and non-money papers stop before Gemini. Each mode gets 300 held-out photos; the dev set only decides the promise. The permutation test stays, with no verdict when B3 answers under 30% of the photos.

**Consequences**:

- (+) Tests 32 to 40 cover the wrong answers the review found; most papers never leave the server.
- (+) "NSX 010626 / HSD 010627" and a shared "NSX/HSD:" label can now be answered.
- (-) About half of the dates with a 2-digit year are refused; the probe counts how common they are.
- (-) 200 more held-out photos, and about 7.4 million VND of notes to photograph.
- (-) The design review stops here: the open questions need photos, not another reading.

### [ADR-009] Easier capture and a clearer way out, from the interviews (22/12/2026)

**Context**: P1 and P3 dislike taking photos one by one, P6's hand shakes, P5 gives up after 3 to 4 refusals, P4 needs dark and very large text, P10 fears older users lose the web page. Automatic capture was the first thing to cut.

**Options**: keep the scope; add live video; add a ready sound, keep automatic capture until last, and fix the interface.

**Decision**: the third. A beep says the phone is still and the light is enough; automatic capture reuses that check and is now cut last. After 3 failed photos MatViet suggests a relative or a Be My Eyes volunteer. Dark, very large interface, pinned to the home screen. Embossed text without ink is a stated limit, tested only in the red-team set.

**Consequences**:

- (+) Four of the complaints get an answer without touching the verifier or the experiment.
- (-) The beep does not say whether the camera points at the text, which P2 and P9 find hardest.
- (-) Vibration probably does not work for a web app on iPhone, so sound carries the signal.
- (-) If week 8 runs late, pilot round 2 goes before automatic capture does.

### [ADR-010] Gemini Helium through OpenRouter, PaddleOCR in its own requirements file (22/12/2026)

**Context**: The probe needs one Gemini model and one OCR. The [Gemini 3 models are marked previous generation](https://aistudio.google.com/docs/models). An already has an OpenRouter key.

**Options**: `gemini-3.8-flash` (marked stable); `gemini-helium` (released 18/12/2026, free and paid tiers); `gemini-4-carbon` (stronger, over twice the price, no free tier). Access: the Google API directly, or [OpenRouter](https://openrouter.ai/google/gemini-helium), which lists the same token price.

**Decision**: `google/gemini-helium` through OpenRouter, called with plain httpx, thinking level `low` (guess, for the 5-second target; the default is `high`). A baseline from an older generation would look weak. The model and the level are settings, and every stored answer keeps both and the name the API returned. Every request is pinned to the Google Vertex endpoint, with no fallback and [zero data retention](https://openrouter.ai/docs/guides/features/zdr) required, because a cheaper or busier endpoint would change the measured latency. Each call is one attempt, so no hidden retry counts as latency. PaddleOCR is pinned in `requirements-ocr.txt`, and the probe compares its mobile and medium models.

**Consequences**:

- (+) No [shutdown date is announced](https://aistudio.google.com/docs/deprecations) for the model.
- (+) CI stays small: tests use a fake Gemini and install no OCR.
- (+) OpenRouter returns the cost of each call, so no price table is kept in the code.
- (-) Photos pass through one more company, and the measured latency includes that extra hop. The pilot consent form must name OpenRouter.
- (-) Buying credits by card [costs 5.5% more](https://openrouter.ai/docs/faq), not included in the cost per photo.
- (-) The model is four days old and the page does not call it stable; check the shutdown list again before the held-out set is locked.
- (-) `low` may make the baseline weaker than `high`; compare both on the probe photos before locking.
- (-) On this laptop the medium OCR took about 8 seconds and the mobile one 0.3 on a drawn image, so only the mobile one fits the target without a GPU.

---

## Log

### 22/12/2026

| Who | What | Time |
| --- | --- | --- |
| An | Photo recipe and week-2 probe script: Gemini Helium on OpenRouter, two ways of asking 5 times, PaddleOCR, stored answers and report (ADR-010) | - |
| An | Trial sheet for the existing apps: 20 expiry-date and 20 banknote trials, result codes and pass rule fixed before testing | - |
| An | Interview changes in PRD and plan: ready beep, automatic capture cut last, dark large interface, embossed text as a limit, tests 41-42 (ADR-009) | - |
| An | 10 interviews (9 blind or low-vision, 1 relative), noted from memory; brief and PRD evidence filled, condition A met | - |
| An | Second external review applied: year window, raw labels, papers stop before Gemini, 300 held-out photos per mode, tests 32-40 (ADR-008) | - |
| An | Research and three adversarial reviews applied: fair B2, ordered exit codes, date-reading rules, tests 21-31, new power simulation (ADR-007) | - |
| An | PRD compared with P-078: retake limit, two more exit codes, zero-violation rule, label matching, pilot round 2 gate, tests 17-20 | - |
| An | Expiry dates and banknotes made equal main tasks: 200 held-out photos each, two comparisons, tests 15 and 16 (ADR-006) | - |

### 21/12/2026

| Who | What | Time |
| --- | --- | --- |
| An | Experiment design fixed after the Gemini evaluation: B3 vs B2 at equal coverage, two thirds hard photos, power simulation (ADR-005) | - |
| An | PRD, brief and plan v2 after the grilling: Gemini baseline, expiry dates first, no labels or Jev, week-2 go/no-go gate (ADR-004) | - |

### 18/12/2026

| Who | What | Time |
| --- | --- | --- |
| An | Brief and PRD v1 rewritten on P-078's structure: B1/B2/B3 baseline, AI-level table, exit codes, guardrails | - |
| An | Repo set up: process files, PRD and plan drafts, FastAPI shell with `/health`, ruff, pytest and CI | - |
