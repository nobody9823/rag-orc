import csv
import json
import re
from pathlib import Path

try:
    import pandas as pd
except ModuleNotFoundError:
    pd = None


BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"


def is_valid_email(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


def read_with_csv_module():
    rows = []
    with (DATA_DIR / "sample_students.csv").open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            row["score"] = int(row["score"])
            row["email_valid"] = is_valid_email(row["email"])
            rows.append(row)
    return rows


def read_with_pandas():
    if pd is None:
        return {
            "average_score": None,
            "top_student": None,
            "note": "Install pandas with: pip install -r requirements.txt",
        }

    frame = pd.read_csv(DATA_DIR / "sample_students.csv")
    return {
        "average_score": float(frame["score"].mean()),
        "top_student": frame.sort_values("score", ascending=False).iloc[0]["name"],
    }


OUTPUT_DIR.mkdir(exist_ok=True)

with (DATA_DIR / "sample_config.json").open(encoding="utf-8") as file:
    config = json.load(file)

students = read_with_csv_module()
stats = read_with_pandas()

report = {
    "passing_score": config["passing_score"],
    "students": students,
    "stats": stats,
}

with (BASE_DIR / config["output_file"]).open("w", encoding="utf-8") as file:
    json.dump(report, file, indent=2)

print("Saved report:", config["output_file"])
