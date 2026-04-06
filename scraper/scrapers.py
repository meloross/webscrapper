from __future__ import annotations

from typing import Any

import requests
import yaml
from bs4 import BeautifulSoup

from scraper.extractors import clean_text, extract_email, extract_phone
from scraper.models import Lead


class UCCScrapeError(RuntimeError):
    pass


class UCCLeadScraper:
    def __init__(self, source_config_path: str = "config/sources.yaml", timeout: int = 20):
        self.source_config_path = source_config_path
        self.timeout = timeout
        with open(source_config_path, "r", encoding="utf-8") as f:
            self.sources = yaml.safe_load(f) or {}

    def scrape_states(self, states: list[str]) -> list[Lead]:
        all_leads: list[Lead] = []
        for state in states:
            state = state.upper().strip()
            leads = self.scrape_state(state)
            all_leads.extend(leads)
        return dedupe_leads(all_leads)

    def scrape_state(self, state: str) -> list[Lead]:
        cfg = self.sources.get(state)
        if not cfg:
            raise UCCScrapeError(f"No config found for state: {state}")

        html = self._fetch(cfg["list_url"])
        return self._parse_listing(state, cfg, html)

    def _fetch(self, url: str) -> str:
        resp = requests.get(
            url,
            timeout=self.timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
            },
        )
        resp.raise_for_status()
        return resp.text

    def _parse_listing(self, state: str, cfg: dict[str, Any], html: str) -> list[Lead]:
        soup = BeautifulSoup(html, "html.parser")
        rows = soup.select(cfg.get("list_selector", ""))

        selectors = cfg.get("field_selectors", {})
        leads: list[Lead] = []

        for row in rows:
            client_name = clean_text(_cell_text(row, selectors.get("client_name")))
            business_name = clean_text(_cell_text(row, selectors.get("business_name")))
            filing_date = clean_text(_cell_text(row, selectors.get("filing_date")))
            contact_block = clean_text(_cell_text(row, selectors.get("contact_block")))

            phone = extract_phone(contact_block)
            email = extract_email(contact_block)

            if not (client_name or business_name):
                continue

            leads.append(
                Lead(
                    client_name=client_name,
                    business_name=business_name,
                    phone_number=phone,
                    email=email,
                    state=state,
                    filing_date=filing_date,
                    source_url=cfg.get("list_url", ""),
                )
            )

        return leads


def _cell_text(row, selector: str | None) -> str:
    if not selector:
        return ""
    cell = row.select_one(selector)
    return cell.get_text(" ", strip=True) if cell else ""


def dedupe_leads(leads: list[Lead]) -> list[Lead]:
    seen: set[tuple[str, str, str, str, str]] = set()
    out: list[Lead] = []
    for lead in leads:
        key = (
            lead.client_name.lower(),
            lead.business_name.lower(),
            lead.phone_number,
            lead.email.lower(),
            lead.state,
        )
        if key in seen:
            continue
        seen.add(key)
        out.append(lead)
    return out
