import requests
import os

API_URL = "http://127.0.0.1:8000/ocr/"
TEST_DIR = "test_samples"
SUPPORTED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".pdf"]

for filename in os.listdir(TEST_DIR):
    if not any(filename.lower().endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        print(f"⚠️  Skipping unsupported file: {filename}")
        continue

    file_path = os.path.join(TEST_DIR, filename)
    print(f"\n🔍 Testing file: {filename}")

    with open(file_path, "rb") as f:
        response = requests.post(
            API_URL,
            files={"file": (filename, f)},
        )

    if response.status_code == 200:
        print("✅ Extracted Text:\n")
        print(response.json()["text"][:500])  # Show only first 500 chars
    else:
        print("❌ Failed:", response.json())
