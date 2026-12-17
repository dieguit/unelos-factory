import sys
from datetime import date

from ledgerline.export import invoices_csv
from ledgerline.reporting import monthly_summary


def main() -> int:
    start, end = date.fromisoformat(sys.argv[1]), date.fromisoformat(sys.argv[2])
    summary = monthly_summary(start, end)
    print(f"Invoices: {summary['invoice_count']}")
    print(f"Total: ${summary['total_cents'] / 100:.2f}")
    print(invoices_csv(start, end), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
