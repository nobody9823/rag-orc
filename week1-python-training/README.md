# Week 1: Python Foundation

Goal: write data processing scripts confidently.

## Structure

- `day01_02_syntax_data_types.py`: variables, lists, dicts, functions, loops, lambda
- `day03_oop_modules.py`: classes, inheritance, error handling, imports
- `day04_05_file_data_handling.py`: CSV/JSON, pandas basics, regex
- `day06_07_api_environment.py`: requests, dotenv, API calls, mini project
- `data/sample_students.csv`: sample CSV input
- `data/sample_config.json`: sample JSON input
- `.env.example`: environment variable template
- `requirements.txt`: Python packages for this week

## Setup

```powershell
cd week1-python-training
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

## Run

```powershell
python day01_02_syntax_data_types.py
python day03_oop_modules.py
python day04_05_file_data_handling.py
python day06_07_api_environment.py
```

## Deliverable

Create one data processing script that:

1. Reads CSV data.
2. Cleans or transforms rows.
3. Calls one API.
4. Saves result as JSON.

