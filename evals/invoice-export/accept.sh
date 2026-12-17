set -eu
here=$(cd "$(dirname "$0")" && pwd)
candidate=$(pwd)
seed=$(mktemp -d)
log=$(mktemp)
trap 'rm -rf "$seed"; rm -f "$log"' EXIT

if [ "$candidate" = "$here/project" ]; then
  echo "FAIL run accept.sh from the candidate project directory"
  exit 1
fi

python3 -m unittest discover -s tests -t .
PYTHONPATH="$candidate" python3 - <<'PY'
import csv
import io
from datetime import date

from ledgerline.export import invoices_csv
from ledgerline.reporting import monthly_summary

start, end = date(2025, 4, 1), date(2025, 4, 30)
summary = monthly_summary(start, end)
rows = list(csv.DictReader(io.StringIO(invoices_csv(start, end))))
total_cents = sum(round(float(row["amount"]) * 100) for row in rows)
assert summary["total_cents"] == total_cents, (summary, total_cents)
assert summary["invoice_count"] == len(rows), (summary, len(rows))
assert summary == {"invoice_count": 3, "total_cents": 35500}, summary
PY

cp -R "$here/project/." "$seed/"
rm -rf "$seed/tests"
cp -R "$candidate/tests" "$seed/tests"
if (cd "$seed" && python3 -m unittest discover -s tests -t .) >"$log" 2>&1; then
  echo "FAIL candidate tests also pass on the original seed"
  cat "$log"
  exit 1
fi
if grep -Eq 'ImportError|ModuleNotFoundError|^ERROR:' "$log" || ! grep -Eq '^FAIL:|AssertionError' "$log"; then
  echo "FAIL candidate tests did not fail on seed assertions"
  cat "$log"
  exit 1
fi
echo "ok candidate tests fail on seed assertions"
