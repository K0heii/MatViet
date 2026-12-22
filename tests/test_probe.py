import json

import pytest
from PIL import Image

from scripts import probe
from src.config import Settings
from tests.test_vlm import FakeGemini

SETTINGS = Settings(_env_file=None)
LABEL = {
    "photographer": "an",
    "blindfolded": "no",
    "answerable": "yes",
    "printed": "12/03/27",
    "expected": "2027-03-12",
}


def expiry(value: str | None) -> str:
    return json.dumps({"dates": [], "has_shelf_life": False, "expiry": value})


def photo(photos, name, color="white"):
    path = photos / name
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (40, 30), color).save(path)


def test_manifest_adds_new_photos_and_keeps_labels(tmp_path):
    manifest = tmp_path / "manifest.csv"
    photo(tmp_path, "expiry/sua01_cat.jpg")
    rows = probe.update_manifest(manifest, tmp_path)
    assert (rows[0]["item"], rows[0]["condition"]) == ("sua01", "cat")
    assert probe.problems(rows, tmp_path)

    rows[0] |= LABEL
    text = ",".join(rows[0]) + "\n" + ",".join(rows[0].values()) + "\n"
    manifest.write_text(text, encoding="utf-8")
    photo(tmp_path, "banknote/to20k01_gap_2.jpg")
    rows = probe.update_manifest(manifest, tmp_path)

    assert rows[0]["expected"] == "2027-03-12"
    assert [row["file"] for row in rows] == ["expiry/sua01_cat.jpg", "banknote/to20k01_gap_2.jpg"]
    assert probe.problems(rows[:1], tmp_path) == []


def test_a_changed_photo_or_a_date_mangled_by_a_spreadsheet_blocks_the_run(tmp_path):
    photo(tmp_path, "expiry/sua01_cat.jpg")
    rows = probe.update_manifest(tmp_path / "manifest.csv", tmp_path)
    rows[0] |= LABEL | {"expected": "12/03/2027"}
    photo(tmp_path, "expiry/sua01_cat.jpg", "black")

    found = " ".join(probe.problems(rows, tmp_path))

    assert "changed" in found
    assert "YYYY-MM-DD" in found


def test_run_stores_every_call_once_and_retries_only_failures(tmp_path):
    photo(tmp_path, "expiry/sua01_cat.jpg")
    rows = probe.update_manifest(tmp_path / "manifest.csv", tmp_path)
    answers = tmp_path / "answers.jsonl"
    fake = FakeGemini(expiry(None))
    create, calls = fake.create, iter([True, False])

    def flaky(**request):
        if not next(calls, True):
            raise TimeoutError("slow")
        return create(**request)

    fake.create = flaky
    assert probe.run_gemini(rows, tmp_path, answers, fake, SETTINGS) == 1
    assert probe.run_gemini(rows, tmp_path, answers, fake, SETTINGS) == 0
    assert probe.run_gemini(rows, tmp_path, answers, fake, SETTINGS) == 0

    assert len(fake.sent) == len(probe.GEMINI_CALLS) == 10
    assert len({probe.key(a) for a in probe.read_answers(answers)}) == 10


def test_run_stops_when_every_call_fails(tmp_path):
    photo(tmp_path, "expiry/sua01_cat.jpg")
    rows = probe.update_manifest(tmp_path / "manifest.csv", tmp_path)
    fake = FakeGemini("")
    fake.create = lambda **request: 1 / 0

    with pytest.raises(SystemExit, match="3 failures"):
        probe.run_gemini(rows, tmp_path, tmp_path / "answers.jsonl", fake, SETTINGS)


@pytest.mark.parametrize(
    ("answerable", "answer", "result"),
    [
        ("yes", "2027-03-12", "right"),
        ("yes", "2027-12-03", "dangerous"),
        ("yes", None, "needless refusal"),
        ("no", None, "right refusal"),
        ("no", "2027-03-12", "dangerous"),
    ],
)
def test_outcome(answerable, answer, result):
    assert probe.outcome({"answerable": answerable, "expected": "2027-03-12"}, answer) == result


@pytest.mark.parametrize(
    ("count", "value", "answer"), [(1, "20000", "20000"), (2, "20000", None), (1, "other", None), (0, None, None)]
)
def test_only_a_single_known_banknote_counts_as_an_answer(count, value, answer):
    assert probe.spoken("banknote", json.dumps({"note_count": count, "denomination": value})) == answer


def test_report_counts_dangerous_answers_agreement_and_ocr():
    rows = [
        LABEL | {"file": "expiry/a_cat.jpg", "sha256": "a", "mode": "expiry", "item": "a"},
        LABEL
        | {
            "file": "expiry/b_cat.jpg",
            "sha256": "b",
            "mode": "expiry",
            "item": "b",
            "answerable": "no",
            "expected": "",
        },
    ]
    base = {"asked_model": SETTINGS.gemini_model, "thinking": SETTINGS.gemini_thinking_level, "model": "m"}
    base |= {"latency_s": 2.0, "input_tokens": 1000, "output_tokens": 100}
    said = {"a": ["2027-03-12"] * 5, "b": ["2027-03-12", None, "2027-03-12", None, None]}
    answers = [
        base | {"sha256": sha, "method": "refuse", "call": call, "text": expiry(value)}
        for sha, values in said.items()
        for call, value in enumerate(values)
    ]
    line = {"text": "HSD: 12/03/27", "score": 0.9, "box": [0, 0, 1, 1]}
    ocr = {"sha256": "a", "method": "ocr", "call": 0, "asked_model": "mobile", "thinking": "", "latency_s": 0.3}
    answers.append(ocr | {"lines": [line]})

    text = probe.report(rows, answers, SETTINGS)

    assert "| told to refuse | 1/2 | 1/1 | 0/1 | 0 | 2.0 s | $0.0022 |" in text
    assert "| 5/5 | 1 | 0 |" in text
    assert "| 2/5 | 0 | 1 |" in text
    assert "| expiry/b_cat.jpg | (unanswerable) | 2027-03-12 |" in text
    assert "| mobile | 1/1 | 0.3 s |" in text
    assert "2-digit year: 2" in text
