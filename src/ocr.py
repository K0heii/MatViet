"""PaddleOCR wrapper. Needs `requirements-ocr.txt`, which CI does not install."""

from typing import Any

import numpy as np
from PIL import Image
from pydantic import BaseModel

# The detection and recognition models of each size. Both drop toned Vietnamese letters ("Hạn" becomes "Hn").
MODELS = {
    "mobile": ("PP-OCRv5_mobile_det", "latin_PP-OCRv5_mobile_rec"),
    "medium": ("PP-OCRv6_medium_det", "PP-OCRv6_medium_rec"),
}


class OcrLine(BaseModel):
    text: str
    score: float
    box: list[int]  # x_min, y_min, x_max, y_max in pixels


def make_reader(size: str) -> Any:
    from paddleocr import PaddleOCR

    detection, recognition = MODELS[size]
    return PaddleOCR(
        text_detection_model_name=detection,
        text_recognition_model_name=recognition,
        use_doc_orientation_classify=False,
        use_doc_unwarping=False,
        use_textline_orientation=False,
    )


def read_lines(reader: Any, image: Image.Image) -> list[OcrLine]:
    pixels = np.asarray(image)[:, :, ::-1]  # PaddleOCR expects BGR
    found = reader.predict(pixels)[0].json["res"]
    rows = zip(found["rec_texts"], found["rec_scores"], found["rec_boxes"], strict=True)
    return [OcrLine(text=text, score=score, box=box) for text, score, box in rows]
