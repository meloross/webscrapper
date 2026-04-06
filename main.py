import argparse
import csv
import os
from datetime import datetime

from scraper.google_sheets import append_leads
from scraper.scrapers import UCCLeadScraper


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scrape UCC leads and push to Google Sheets")
    parser.add_argument(
        "--states",
        nargs="+",
        required=True,
        help="State codes, e.g. FL TX CA",
    )
    parser.add_argument("--sheet-id", default="", help="Google Sheet ID")
    parser.add_argument("--worksheet", default="Leads", help="Worksheet/tab name")
    parser.add_argument("--csv-out", default="", help="Optional output CSV path")
    return parser.parse_args()


def write_csv(csv_path: str, leads) -> None:
    os.makedirs(os.path.dirname(csv_path), exist_ok=True) if os.path.dirname(csv_path) else None
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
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
        for lead in leads:
            writer.writerow(lead.as_row())


def main() -> None:
    args = parse_args()
    scraper = UCCLeadScraper()

    leads = scraper.scrape_states(args.states)

    print(f"[{datetime.utcnow().isoformat()}Z] Collected {len(leads)} leads")

    if args.csv_out:
        write_csv(args.csv_out, leads)
        print(f"Wrote CSV: {args.csv_out}")

    if args.sheet_id:
        inserted = append_leads(args.sheet_id, args.worksheet, leads)
        print(f"Inserted {inserted} leads into Google Sheet worksheet '{args.worksheet}'")
    else:
        print("No --sheet-id supplied. Skipped Google Sheets upload.")


if __name__ == "__main__":
    main()
