import csv
import io
from datetime import date

from ledgerline.data import INVOICES
from ledgerline.reporting import in_period


def invoices_csv(start: date, end: date) -> str:
    invoices = [
        invoice for invoice in in_period(INVOICES, start, end)
        if invoice.status != "void"
    ]
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("invoice", "customer", "issued", "status", "amount"))
    for invoice in invoices:
        writer.writerow((
            invoice.number,
            invoice.customer,
            invoice.issued.isoformat(),
            invoice.status,
            f"{invoice.amount_cents / 100:.2f}",
        ))
    return output.getvalue()
