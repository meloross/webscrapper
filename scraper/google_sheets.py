import os
from typing import Iterable

import gspread
from google.oauth2.service_account import Credentials

from scraper.models import Lead

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _get_client() -> gspread.Client:
    creds_path = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()
    if not creds_path:
        raise RuntimeError(
            "GOOGLE_SERVICE_ACCOUNT_JSON env var is required to upload to Google Sheets."
        )
    credentials = Credentials.from_service_account_file(creds_path, scopes=SCOPES)
    return gspread.authorize(credentials)


def append_leads(sheet_id: str, worksheet_name: str, leads: Iterable[Lead]) -> int:
    rows = [lead.as_row() for lead in leads]
    if not rows:
        return 0

    client = _get_client()
    sheet = client.open_by_key(sheet_id)

    try:
        ws = sheet.worksheet(worksheet_name)
    except gspread.WorksheetNotFound:
        ws = sheet.add_worksheet(title=worksheet_name, rows=1000, cols=20)
        ws.append_row(
            [
                "Client Name",
                "Business Name",
                "Phone Number",
                "Email",
                "State",
                "Filing Date",
                "Source URL",
            ]
        )

    ws.append_rows(rows, value_input_option="USER_ENTERED")
    return len(rows)
