from datetime import date

from ledgerline.data import INVOICES, Invoice


def in_period(invoices: tuple[Invoice, ...], start: date, end: date) -> list[Invoice]:
    return [invoice for invoice in invoices if start <= invoice.issued <= end]


def monthly_summary(start: date, end: date) -> dict[str, int]:
    invoices = in_period(INVOICES, start, end)
    return {
        "invoice_count": len(invoices),
        "total_cents": sum(invoice.amount_cents for invoice in invoices),
    }
