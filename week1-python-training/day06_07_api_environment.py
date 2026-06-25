import json
import os
from pathlib import Path
from urllib.request import urlopen

try:
    import requests
except ModuleNotFoundError:
    requests = None

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None


BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"


def fetch_post(post_id):
    base_url = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")
    url = f"{base_url}/posts/{post_id}"

    if requests is not None:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()

    with urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def build_mini_project_report():
    post = fetch_post(1)
    return {
        "source": "jsonplaceholder",
        "post_id": post["id"],
        "title": post["title"],
        "body_length": len(post["body"]),
    }


if load_dotenv is not None:
    load_dotenv(BASE_DIR / ".env")
OUTPUT_DIR.mkdir(exist_ok=True)

report = build_mini_project_report()
output_file = OUTPUT_DIR / "api_report.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=2)

print("Saved API report:", output_file)
