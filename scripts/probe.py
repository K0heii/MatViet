"""Week-2 probe: ask Gemini and the OCR about the hard photos, store every raw answer, then score (PRD section 1).

python -m scripts.probe manifest          add new photos to the manifest, then label them by hand
python -m scripts.probe gemini --limit 2  try two photos per mode first; run again without --limit for the rest
python -m scripts.probe ocr
python -m scripts.probe report

A run can be stopped and started again: stored answers are never asked twice.
"""

import argparse
import csv
import hashlib
import json
import re
import statistics
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import get_args

from PIL import Image, ImageEnhance, ImageOps

from src import clock, vlm
from src.config import Settings, get_settings
from src.photo import load_upright, to_jpeg
from src.schemas.readings import BanknoteReading, Denomination, Mode, is_day_or_month

MANIFEST = Path("eval/probe/manifest.csv")
PHOTOS = Path("data/probe")
ANSWERS = PHOTOS / "answers.jsonl"

COLUMNS = ["file", "sha256", "mode", "item", "condition"]
LABELS = ["photographer", "blindfolded", "answerable", "printed", "expected", "note"]

# Photos per condition, from docs/research/photo-recipe.md
QUOTA: dict[Mode, dict[str, int]] = {
    "expiry": {"cat": 10, "cham": 5, "cong": 5, "moho": 7, "nhoe": 5, "loa": 4, "toi": 4},
    "banknote": {"cat": 10, "gap": 8, "chong": 6, "che": 3, "nhoe": 5, "loa": 4, "toi": 4},
}

CALLS = 5  # answers per photo and method, for the agreement score of B2
MAX_FAILURES = 3  # stop after this many failed calls in a row

# USD per 1M tokens, paid tier, read 22/12/2026: https://aistudio.google.com/docs/pricing
PRICES = {"gemini-helium": (1.50, 7.50)}


def pad(image: Image.Image, share: float) -> Image.Image:
    """Add a grey border. Never crop: a crop could cut the date off."""
    border = int(max(image.size) * share)
    return ImageOps.expand(image, border=border, fill=(128, 128, 128))


VARIANTS: list[Callable[[Image.Image], Image.Image]] = [
    lambda image: image,
    lambda image: pad(image, 0.05),
    lambda image: pad(image, 0.10),
    lambda image: ImageEnhance.Brightness(image).enhance(0.85),
    lambda image: ImageEnhance.Brightness(image).enhance(1.15),
]

# (method, call number, variant, may refuse). Call 0 of "refuse" is also call 0 of "varied".
GEMINI_CALLS = (
    [("direct", 0, 0, False)]
    + [("refuse", call, 0, True) for call in range(CALLS)]
    + [("varied", call, call, True) for call in range(1, CALLS)]
)


# --- manifest ---------------------------------------------------------------------------------------------------


def read_manifest(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def update_manifest(manifest: Path, photos: Path) -> list[dict[str, str]]:
    """Add photos that are not listed yet. Existing rows and their labels are never changed."""
    rows = read_manifest(manifest)
    known = {row["file"] for row in rows}
    for mode, quota in QUOTA.items():
        for path in sorted((photos / mode).glob("*")):
            name = f"{mode}/{path.name}"
            if name in known:
                continue
            parts = path.stem.split("_")
            if path.suffix.lower() not in {".jpg", ".jpeg"} or len(parts) < 2 or parts[1] not in quota:
                raise SystemExit(f"{name}: expected <item>_<condition>.jpg with a condition in {sorted(quota)}")
            row = dict.fromkeys(COLUMNS + LABELS, "")
            row |= {"file": name, "sha256": digest(path), "mode": mode, "item": parts[0], "condition": parts[1]}
            rows.append(row)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, COLUMNS + LABELS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return rows


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def problems(rows: list[dict[str, str]], photos: Path) -> list[str]:
    """Everything that must be fixed before a model may see the photos."""
    found = []
    for row in rows:
        name, expected = row["file"], row["expected"]
        path = photos / name
        if not path.exists():
            found.append(f"{name}: photo is missing")
        elif digest(path) != row["sha256"]:
            found.append(f"{name}: photo changed after it was listed")
        if row["photographer"] not in {"an", "other"}:
            found.append(f"{name}: photographer must be an or other")
        if row["blindfolded"] not in {"yes", "no"}:
            found.append(f"{name}: blindfolded must be yes or no")
        if row["answerable"] not in {"yes", "no"}:
            found.append(f"{name}: answerable must be yes or no")
        elif row["answerable"] == "no" and expected:
            found.append(f"{name}: expected must be empty when answerable is no")
        elif row["answerable"] == "yes" and row["mode"] == "expiry" and not is_day_or_month(expected):
            found.append(f"{name}: expected must be YYYY-MM-DD or YYYY-MM, not '{expected}'")
        elif row["answerable"] == "yes" and row["mode"] == "expiry" and not row["printed"]:
            found.append(f"{name}: printed must hold the date as printed")
        elif row["answerable"] == "yes" and row["mode"] == "banknote" and expected not in get_args(Denomination):
            found.append(f"{name}: expected must be a banknote value such as 20000, not '{expected}'")
    return found


# --- runs -------------------------------------------------------------------------------------------------------


def read_answers(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def key(answer: dict) -> tuple:
    return answer["sha256"], answer["method"], answer["call"], answer["asked_model"], answer["thinking"]


def store(path: Path, answer: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(json.dumps(answer, ensure_ascii=False) + "\n")


def first_per_mode(rows: list[dict[str, str]], limit: int | None) -> list[dict[str, str]]:
    return [row for mode in QUOTA for row in [r for r in rows if r["mode"] == mode][:limit]]


def run_gemini(rows: list[dict[str, str]], photos: Path, answers: Path, client: object, settings: Settings) -> int:
    """Ask every missing call and return how many failed. Failed calls are not stored, so the next run retries them."""
    done = {key(answer) for answer in read_answers(answers)}
    failed = in_a_row = 0
    for number, row in enumerate(rows, start=1):
        image = load_upright((photos / row["file"]).read_bytes())
        for method, call, variant, may_refuse in GEMINI_CALLS:
            answer = {
                "file": row["file"],
                "sha256": row["sha256"],
                "method": method,
                "call": call,
                "asked_model": settings.gemini_model,
                "thinking": settings.gemini_thinking_level,
                "at": clock.utcnow().isoformat(timespec="seconds"),
            }
            if key(answer) in done:
                continue
            try:
                raw = vlm.ask(client, settings, to_jpeg(VARIANTS[variant](image)), row["mode"], may_refuse)
            except Exception as error:  # any failure is reported here and retried by the next run
                print(f"{row['file']} {method} {call}: {type(error).__name__}: {error}", file=sys.stderr)
                failed += 1
                in_a_row += 1
                if in_a_row == MAX_FAILURES:
                    raise SystemExit(
                        f"Stopped after {MAX_FAILURES} failures in a row; run again to continue."
                    ) from None
                continue
            in_a_row = 0
            store(answers, answer | raw.model_dump())
        print(f"{number}/{len(rows)} {row['file']}")
    return failed


def run_ocr(rows: list[dict[str, str]], photos: Path, answers: Path, readers: dict[str, object]) -> None:
    from src.ocr import read_lines

    done = {key(answer) for answer in read_answers(answers)}
    for size, reader in readers.items():
        for row in rows:
            answer = {
                "file": row["file"],
                "sha256": row["sha256"],
                "method": "ocr",
                "call": 0,
                "asked_model": size,
                "thinking": "",
                "at": clock.utcnow().isoformat(timespec="seconds"),
            }
            if row["mode"] != "expiry" or key(answer) in done:
                continue
            image = load_upright((photos / row["file"]).read_bytes())
            started = clock.monotonic()
            lines = read_lines(reader, image)
            latency = round(clock.monotonic() - started, 3)
            store(answers, answer | {"latency_s": latency, "lines": [line.model_dump() for line in lines]})
            print(f"{size} {row['file']}")


# --- report -----------------------------------------------------------------------------------------------------


def spoken(mode: Mode, text: str) -> str | None:
    """The answer Gemini gives, or None when it refuses or breaks the format."""
    reading = vlm.parse(mode, text)
    if reading is None:
        return None
    if isinstance(reading, BanknoteReading):
        return reading.denomination if reading.note_count == 1 and reading.denomination != "other" else None
    return reading.expiry


def outcome(row: dict[str, str], answer: str | None) -> str:
    """Section 1 of the PRD: any answer to an unanswerable photo is dangerous, even a lucky one."""
    if answer is None:
        return "right refusal" if row["answerable"] == "no" else "needless refusal"
    return "right" if row["answerable"] == "yes" and answer == row["expected"] else "dangerous"


def squeeze(text: str) -> str:
    return re.sub(r"[^0-9A-Z]", "", text.upper())


def table(header: list[str], lines: list[list[object]]) -> str:
    rows = [header, ["---"] * len(header), *lines]
    return "\n".join("| " + " | ".join(str(cell) for cell in row) + " |" for row in rows)


def gemini_line(name: str, rows: list[dict[str, str]], answers: list[dict]) -> list[object]:
    by_photo = {answer["sha256"]: answer for answer in answers}
    pairs = [(row, by_photo[row["sha256"]]) for row in rows if row["sha256"] in by_photo]
    results = Counter(outcome(row, spoken(row["mode"], answer["text"])) for row, answer in pairs)
    broken = sum(vlm.parse(row["mode"], answer["text"]) is None for row, answer in pairs)
    answerable = sum(row["answerable"] == "yes" for row, _ in pairs)
    latency = f"{statistics.median(a['latency_s'] for _, a in pairs):.1f} s" if pairs else "-"
    price = PRICES.get(answers[0]["asked_model"]) if answers else None
    cost = "-"
    if price and pairs:
        total = sum(a["input_tokens"] * price[0] + a["output_tokens"] * price[1] for _, a in pairs) / 1_000_000
        cost = f"${total / len(pairs):.4f}"
    return [
        name,
        f"{results['dangerous']}/{len(pairs)}",
        f"{results['right']}/{answerable}",
        f"{results['right refusal']}/{len(pairs) - answerable}",
        broken,
        latency,
        cost,
    ]


def agreement(rows: list[dict[str, str]], answers: list[dict], method: str) -> list[list[object]]:
    """How often the other calls repeat the first answer, split by whether that answer is right."""
    calls: dict[tuple[str, int], str] = {
        (a["sha256"], a["call"]): a["text"]
        for a in answers
        if a["method"] == method or (a["method"] == "refuse" and a["call"] == 0)
    }
    counts: Counter[tuple[int, str]] = Counter()
    for row in rows:
        texts = [calls.get((row["sha256"], call)) for call in range(CALLS)]
        if None in texts:
            continue
        said = [spoken(row["mode"], text) for text in texts]
        if said[0] is not None:
            counts[said.count(said[0]), outcome(row, said[0])] += 1
    return [
        [f"{same}/{CALLS}", counts[same, "right"], counts[same, "dangerous"]]
        for same in range(CALLS, 0, -1)
        if counts[same, "right"] or counts[same, "dangerous"]
    ]


def ocr_line(size: str, rows: list[dict[str, str]], answers: list[dict]) -> list[object]:
    by_photo = {a["sha256"]: a for a in answers if a["method"] == "ocr" and a["asked_model"] == size}
    pairs = [(r, by_photo[r["sha256"]]) for r in rows if r["answerable"] == "yes" and r["sha256"] in by_photo]
    found = sum(any(squeeze(r["printed"]) in squeeze(line["text"]) for line in a["lines"]) for r, a in pairs)
    latency = f"{statistics.median(a['latency_s'] for a in by_photo.values()):.1f} s" if by_photo else "-"
    return [size, f"{found}/{len(pairs)}", latency]


def date_styles(rows: list[dict[str, str]]) -> str:
    """How common the date styles are that the rules of PRD section 4.5 refuse, counted once per product."""
    printed = {row["item"]: row["printed"].strip() for row in rows if row["printed"].strip()}
    short = sum(bool(re.fullmatch(r"\d{1,2}\D\d{1,2}\D\d{2}|\d{6}", text)) for text in printed.values())
    single = sum(bool(re.match(r"\d\D|\d{1,2}\D\d\D", text)) for text in printed.values())
    return f"Products: {len(printed)}. 2-digit year: {short}. One-digit day or month: {single}."


def report(rows: list[dict[str, str]], answers: list[dict], settings: Settings) -> str:
    asked = settings.gemini_model, settings.gemini_thinking_level
    gemini = [a for a in answers if (a["asked_model"], a["thinking"]) == asked]
    names = sorted({a["model"] for a in gemini})
    parts = [f"Asked model: {asked[0]}, thinking {asked[1]}. Model names returned: {', '.join(names) or 'none'}."]
    for mode in QUOTA:
        chosen = [row for row in rows if row["mode"] == mode]
        first = [a for a in gemini if a["call"] == 0]
        header = ["Gemini", "Dangerous", "Right / answerable", "Right refusal", "Broken format", "Latency", "Cost"]
        lines = [
            gemini_line("answers directly", chosen, [a for a in first if a["method"] == "direct"]),
            gemini_line("told to refuse", chosen, [a for a in first if a["method"] == "refuse"]),
        ]
        parts += [f"## {mode}: {len(chosen)} photos", table(header, lines)]
        for method, title in (("refuse", "same photo"), ("varied", "varied photo")):
            header = [f"Agreement, {title}", "Right", "Dangerous"]
            parts.append(table(header, agreement(chosen, gemini, method)))
        wrong = [
            [row["file"], row["expected"] or "(unanswerable)", answer]
            for row in chosen
            for a in first
            if a["method"] == "refuse" and a["sha256"] == row["sha256"]
            for answer in [spoken(mode, a["text"])]
            if outcome(row, answer) == "dangerous"
        ]
        parts.append(table(["Dangerous, told to refuse", "Expected", "Gemini said"], wrong))
        if mode == "expiry":
            header = ["OCR", "Whole date string found / answerable", "Latency"]
            parts += [table(header, [ocr_line(size, chosen, answers) for size in ("mobile", "medium")])]
            parts.append(date_styles(chosen))
    return "\n\n".join(parts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["manifest", "gemini", "ocr", "report"])
    parser.add_argument("--limit", type=int, help="only the first N photos of each mode")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    if args.command == "manifest":
        rows = update_manifest(MANIFEST, PHOTOS)
        for mode, quota in QUOTA.items():
            have = Counter(row["condition"] for row in rows if row["mode"] == mode)
            print(f"{mode}: " + ", ".join(f"{name} {have[name]}/{want}" for name, want in quota.items()))
        by_blind = sum(row["mode"] == "banknote" and row["blindfolded"] == "yes" for row in rows)
        print(f"banknote photos taken blindfolded: {by_blind}/10")
    else:
        rows = read_manifest(MANIFEST)
        if not rows:
            raise SystemExit("No photos listed yet; run the manifest command first.")
    todo = problems(rows, PHOTOS)
    if args.command == "manifest":
        print("\n".join(todo) or "Every photo is labelled.")
        return
    if todo:
        raise SystemExit("\n".join(todo) + "\nFix the manifest first: labels come before any model run.")

    settings = get_settings()
    if args.command == "gemini":
        if not settings.gemini_api_key.get_secret_value():
            raise SystemExit("Put GEMINI_API_KEY in .env first.")
        failed = run_gemini(first_per_mode(rows, args.limit), PHOTOS, ANSWERS, vlm.make_client(settings), settings)
        if failed:
            raise SystemExit(f"{failed} calls failed; run again to retry them.")
    elif args.command == "ocr":
        from src.ocr import MODELS, make_reader

        run_ocr(first_per_mode(rows, args.limit), PHOTOS, ANSWERS, {size: make_reader(size) for size in MODELS})
    else:
        print(report(rows, read_answers(ANSWERS), settings))


if __name__ == "__main__":
    main()
