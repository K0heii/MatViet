import json
from io import BytesIO

import httpx
import pytest
from PIL import Image

from src import vlm
from src.config import Settings
from src.photo import load_upright, to_jpeg
from src.schemas.readings import PHOTO_MAX_SIDE

SETTINGS = Settings(_env_file=None)


def reply(text: str) -> dict:
    return {"model": "returned", "choices": [{"message": {"content": text}}], "usage": {"cost": 0.0022}}


class FakeGemini(httpx.Client):
    """Answers every request with `body`, without a network."""

    def __init__(self, body: dict, status: int = 200):
        self.sent: list[dict] = []

        def handle(request: httpx.Request) -> httpx.Response:
            self.sent.append(json.loads(request.content))
            return httpx.Response(status, json=body)

        super().__init__(base_url="https://fake.test", transport=httpx.MockTransport(handle))


def test_ask_sends_the_refusal_advice_only_when_allowed():
    fake = FakeGemini(reply("{}"))

    answer = vlm.ask(fake, SETTINGS, b"jpeg", "expiry", may_refuse=True)
    vlm.ask(fake, SETTINGS, b"jpeg", "expiry", may_refuse=False)

    assert (answer.text, answer.model, answer.cost_usd) == ("{}", "returned", 0.0022)
    assert "blind" in fake.sent[0]["messages"][0]["content"]
    assert "blind" not in fake.sent[1]["messages"][0]["content"]
    assert all(request["provider"]["zdr"] is True for request in fake.sent)


@pytest.mark.parametrize(
    ("body", "status"),
    [
        ({"error": {"code": 402, "message": "no credits"}}, 402),
        ({"error": {"code": 502, "message": "model down"}}, 200),
        ({"model": "m", "choices": [{"message": {"content": "{"}, "error": {"message": "cut"}}]}, 200),
        ({"model": "m", "choices": []}, 200),
    ],
)
def test_a_failed_call_is_never_taken_for_an_answer(body, status):
    with pytest.raises(RuntimeError, match="OpenRouter"):
        vlm.ask(FakeGemini(body, status), SETTINGS, b"jpeg", "expiry", may_refuse=True)


@pytest.mark.parametrize(
    ("mode", "text"),
    [
        ("expiry", "Hạn dùng là 12/03/2027"),
        ("expiry", '{"dates": [], "has_shelf_life": false, "expiry": "2027-02-31"}'),
        ("expiry", '{"dates": [], "has_shelf_life": false, "expiry": "12/03/2027"}'),
        ("banknote", '{"note_count": 1, "denomination": "30000"}'),
    ],
)
def test_parse_rejects_anything_outside_the_format(mode, text):
    assert vlm.parse(mode, text) is None


def test_photo_is_turned_upright_shrunk_and_stripped_of_phone_data():
    exif = Image.Exif()
    exif[0x0112] = 6  # rotated a quarter turn
    exif[0x010F] = "PhoneMaker"
    buffer = BytesIO()
    Image.new("RGB", (4000, 2000)).save(buffer, "JPEG", exif=exif)

    sent = Image.open(BytesIO(to_jpeg(load_upright(buffer.getvalue()))))

    assert sent.size == (PHOTO_MAX_SIDE // 2, PHOTO_MAX_SIDE)
    assert not sent.getexif()
