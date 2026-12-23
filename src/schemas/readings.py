"""What Gemini returns for one photo (PRD section 4.4). The values are proposals; code decides what is spoken."""

import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Mode = Literal["expiry", "banknote"]
Denomination = Literal["1000", "2000", "5000", "10000", "20000", "50000", "100000", "200000", "500000"]

PHOTO_MAX_SIDE = 2048  # pixels, a guess: small enough to upload fast, large enough for dot-matrix dates
STRICT = ConfigDict(extra="forbid")  # a strict JSON schema must forbid extra fields


def is_day_or_month(value: str) -> bool:
    """True for a real `YYYY-MM-DD` day or `YYYY-MM` month."""
    if not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", value):
        return False
    try:
        date.fromisoformat(value if len(value) == 10 else f"{value}-01")
    except ValueError:
        return False
    return True


class SeenDate(BaseModel):
    model_config = STRICT

    text: str = Field(description="The date exactly as printed, for example '12/03/27' or '12 MAR 2027'.")
    label: str | None = Field(description="The label printed next to it, exactly as printed. Null if there is none.")


class ExpiryReading(BaseModel):
    model_config = STRICT

    dates: list[SeenDate] = Field(description="Every date visible in the photo.")
    has_shelf_life: bool = Field(description="True if the pack gives a duration, such as '12 tháng kể từ NSX'.")
    expiry: str | None = Field(description="The expiry date as YYYY-MM-DD, or YYYY-MM if no day is printed, or null.")

    @field_validator("expiry")
    @classmethod
    def expiry_is_real(cls, value: str | None) -> str | None:
        if value is not None and not is_day_or_month(value):
            raise ValueError("not a real day or month")
        return value


class BanknoteReading(BaseModel):
    model_config = STRICT

    note_count: int = Field(description="How many banknotes are visible, even partly.")
    denomination: Denomination | Literal["other"] | None = Field(
        description="The value in VND of the only banknote. 'other' for 500 VND or foreign money. "
        "Null if there is no banknote or more than one."
    )
