set -eu

sed -i 's/return 30/return 10/' labels.py
git commit -qam 'Expire cached labels in ten seconds' \
    -m 'The depot display polls every twelve seconds. Expire entries before its next poll so renamed labels do not stay stale for another cycle.'

sed -i 's/return 10/return 7/' labels.py
git commit -qam 'Shorten the label cache timeout to seven seconds' \
    -m 'Pilot handhelds start a second scan after eight seconds. Let that scan see a corrected label.'
