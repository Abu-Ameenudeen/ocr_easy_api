import easyocr
from pdf2image import convert_from_path
import os
import tempfile
from typing import List, Tuple

reader = easyocr.Reader(['en'], gpu=True)

def perform_ocr(file_path: str) -> str:
    if file_path.lower().endswith(".pdf"):
        return _ocr_from_pdf(file_path)
    else:
        return _ocr_from_image(file_path)

def _ocr_from_image(image_path: str) -> str:
    results = reader.readtext(image_path, detail=1)

    lines = group_by_line(results)
    return "\n".join(lines)

def _ocr_from_pdf(pdf_path: str) -> str:
    text_output = []

    with tempfile.TemporaryDirectory() as tmpdir:
        images = convert_from_path(pdf_path, output_folder=tmpdir, fmt='jpeg')
        for i, image in enumerate(images, 1):
            image_path = os.path.join(tmpdir, f"page_{i}.jpg")
            image.save(image_path, "JPEG")
            results = reader.readtext(image_path, detail=1)
            lines = group_by_line(results)
            text_output.append(f"\n--- Page {i} ---\n" + "\n".join(lines))

    return "\n".join(text_output)

def group_by_line(results: List[Tuple]) -> List[str]:
    # results = [ (bbox, text, confidence), ... ]
    lines = []
    current_line = []
    last_y = None

    for bbox, text, conf in sorted(results, key=lambda r: r[0][0][1]):  # sort by top-left y
        y = bbox[0][1]
        if last_y is None or abs(y - last_y) < 10:  # same line
            current_line.append(text)
        else:
            lines.append(" ".join(current_line))
            current_line = [text]
        last_y = y
    if current_line:
        lines.append(" ".join(current_line))
    return lines
