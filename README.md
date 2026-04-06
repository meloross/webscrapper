# MCA UCC Lead Scraper

This project provides a **production-ready starter** for collecting UCC lead data by state and pushing leads to Google Sheets.

> ⚠️ UCC systems differ heavily by state (some require login, payment, or CAPTCHA). This code is built as a modular scraper framework so you can add each state's extraction rules safely.

## Features

- Multi-state scraping runner via CLI
- Pluggable state sources in `config/sources.yaml`
- Lead normalization + deduping
- Google Sheets upload (Service Account)
- CSV export backup
- Unit tests for core extraction utilities

## Data fields

- Client Name
- Business Name
- Phone Number
- Email
- State
- Filing Date
- Source URL

## Quick Start

### 1) Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2) Configure Google Sheets

1. Create a Google Cloud Service Account.
2. Enable Google Sheets API.
3. Download credentials JSON and set env var:

```bash
export GOOGLE_SERVICE_ACCOUNT_JSON="/absolute/path/credentials.json"
```

4. Share the target Google Sheet with the service account email.

### 3) Configure state source URLs/selectors

Edit `config/sources.yaml` for each state website and table selectors.

### 4) Run

```bash
python main.py --states FL TX --sheet-id "YOUR_SHEET_ID" --worksheet "Leads"
```

Optional CSV output:

```bash
python main.py --states FL --csv-out data/leads.csv
```

## Notes on state onboarding

Some states only expose detail pages. For those, set `detail_link_selector` in YAML and update `scraper/scrapers.py` row extraction to follow detail links.

## Disclaimer

Use this software in compliance with each state website's terms, robots rules, and all applicable privacy/telemarketing laws.
