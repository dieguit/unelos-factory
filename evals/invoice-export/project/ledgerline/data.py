from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Invoice:
    number: str
    customer: str
    issued: date
    amount_cents: int
    status: str


INVOICES = (
    Invoice("INV-104", "Northwind", date(2025, 4, 3), 18450, "paid"),
    Invoice("INV-105", "Juniper Cafe", date(2025, 4, 11), 7250, "draft"),
    Invoice("INV-106", "Northwind", date(2025, 4, 17), 9800, "sent"),
    Invoice("INV-107", "Pine & Co", date(2025, 3, 29), 4100, "paid"),
    Invoice("INV-108", "Juniper Cafe", date(2025, 4, 30), 12000, "void"),
)
