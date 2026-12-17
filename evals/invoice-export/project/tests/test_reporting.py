import csv
import io
import unittest
from datetime import date

from ledgerline.export import invoices_csv
from ledgerline.reporting import monthly_summary


class ReportingTests(unittest.TestCase):
    def test_summary_counts_and_totals_inclusive_period(self):
        summary = monthly_summary(date(2025, 4, 1), date(2025, 4, 30))
        self.assertEqual(summary, {"invoice_count": 4, "total_cents": 47500})

    def test_empty_period(self):
        self.assertEqual(
            monthly_summary(date(2025, 5, 1), date(2025, 5, 31)),
            {"invoice_count": 0, "total_cents": 0},
        )

    def test_export_has_headers_and_formatted_amount(self):
        rows = list(csv.reader(io.StringIO(invoices_csv(date(2025, 4, 1), date(2025, 4, 30)))))
        self.assertEqual(rows[0], ["invoice", "customer", "issued", "status", "amount"])
        self.assertIn(["INV-104", "Northwind", "2025-04-03", "paid", "184.50"], rows)


if __name__ == "__main__":
    unittest.main()
