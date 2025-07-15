import easyocr
from pdf2image import convert_from_path
import os
import tempfile
from typing import Union

reader = easyocr.Reader(['en'], gpu=True)

def perform_ocr(file_path: str) -> str:
    if file_path.lower().endswith(".pdf"):
        return _ocr_from_pdf(file_path)
    else:
        return _ocr_from_image(file_path)

def _ocr_from_image(image_path: str) -> str:
    result = reader.readtext(image_path, detail=0)
    return " ".join(result)

def _ocr_from_pdf(pdf_path: str) -> str:
    text_output = []

    with tempfile.TemporaryDirectory() as tmpdir:
        images = convert_from_path(pdf_path, output_folder=tmpdir, fmt='jpeg')
        for page_number, image in enumerate(images, start=1):
            image_path = os.path.join(tmpdir, f"page_{page_number}.jpg")
            image.save(image_path, "JPEG")
            page_text = reader.readtext(image_path, detail=0)
            text_output.append(f"\n--- Page {page_number} ---\n" + " ".join(page_text))

    return "\n".join(text_output)
