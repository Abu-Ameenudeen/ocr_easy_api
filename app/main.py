from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from app.ocr import perform_ocr
import os
import shutil
import logging
import json
from datetime import datetime

app = FastAPI()

UPLOAD_DIR = "static/uploads"
RESULTS_DIR = "results"
LOGS_DIR = "logs"

# Ensure directories exist
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

# Logging config
log_file_path = os.path.join(LOGS_DIR, "ocr_api.log")
logging.basicConfig(
    filename=log_file_path,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

@app.post("/ocr/")
async def ocr_image(file: UploadFile = File(...)):
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(UPLOAD_DIR, f"{timestamp}_{file.filename}")

        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Run OCR
        extracted_text = perform_ocr(file_path)

        # Save result to JSON file
        result_data = {
            "filename": file.filename,
            "saved_path": file_path,
            "timestamp": timestamp,
            "text": extracted_text
        }

        result_file = os.path.join(RESULTS_DIR, f"{timestamp}_{file.filename}.json")
        with open(result_file, "w", encoding="utf-8") as f:
            json.dump(result_data, f, indent=2)
            
        # Save plain text to TXT file
        txt_file = os.path.join(RESULTS_DIR, f"{timestamp}_{file.filename}.txt")
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(extracted_text)

        # Log success
        logging.info(f"OCR successful: {file.filename} → {result_file}")

        return JSONResponse(content={"text": extracted_text})

    except Exception as e:
        logging.error(f"OCR failed for {file.filename}: {str(e)}")
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.get("/")
def home():
    return {"message": "OCR API is live. Go to /docs to use it."}
