from dataclasses import dataclass


@dataclass(frozen=True)
class Lead:
    client_name: str
    business_name: str
    phone_number: str
    email: str
    state: str
    filing_date: str
    source_url: str

    def as_row(self) -> list[str]:
        return [
            self.client_name,
            self.business_name,
            self.phone_number,
            self.email,
            self.state,
            self.filing_date,
            self.source_url,
        ]
