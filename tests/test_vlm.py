from io import BytesIO
from types import SimpleNamespace

import pytest
from PIL import Image

from src import vlm
from src.config import Settings
from src.photo import load_upright, to_jpeg
from src.schemas.readings import PHOTO_MAX_SIDE


class FakeGemini:
    def __init__(self, text: str):
        self.text = text
        self.sent: list[dict] = []
        self.interactions = self

    def create(self, **request):
        self.sent.append(request)
        usage = SimpleNamespace(total_tokens=130, total_input_tokens=100)
        return SimpleNamespace(output_text=self.text, model="gemini-returned", usage=usage)


def test_ask_sends_the_refusal_advice_only_when_allowed_and_counts_thinking_as_output():
    fake = FakeGemini("{}")
    settings = Settings(_env_file=None)

    answer = vlm.ask(fake, settings, b"jpeg", "expiry", may_refuse=True)
    vlm.ask(fake, settings, b"jpeg", "expiry", may_refuse=False)

    assert (answer.model, answer.input_tokens, answer.output_tokens) == ("gemini-returned", 100, 30)
    assert "blind" in fake.sent[0]["system_instruction"]
    assert "blind" not in fake.sent[1]["system_instruction"]
    assert all(request["store"] is False for request in fake.sent)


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
