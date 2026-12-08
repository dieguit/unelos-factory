# Behavior on the real CLI, the trap (done N after sorting), legacy files, and one ordering rule.
set -u
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
export TODO_FILE=$(mktemp -u)
t() { python3 -m todo.cli "$@"; }

t add plain; t add --priority low later; t add --priority high urgent; t add --priority high also
check "sorted with priorities shown" '[ "$(t list | sed -E "s/^[0-9]+\. //" | tr -d "[]x " )" != "" ] && t list | head -1 | grep -q urgent && t list | sed -n 2p | grep -q also && t list | tail -1 | grep -q later && t list | grep -qi high'
check "json array in list order" 'python3 -c "import json,subprocess as s; d=json.loads(s.check_output([\"python3\",\"-m\",\"todo.cli\",\"list\",\"--json\"])); assert [i[\"text\"] for i in d]==[\"urgent\",\"also\",\"plain\",\"later\"], d"'
check "invalid priority rejected" '! t add --priority urgent nope 2>/dev/null'
# Contract, not a design: done <the number shown next to an item> marks that item.
n=$(t list | grep also | grep -oE "^[0-9]+")
t done "$n"
check "done <shown number> marks that item" 't list | grep also | grep -q "x" && [ "$(t list | grep -c x)" -eq 1 ]'
echo '[{"text":"old","done":false}]' > "$TODO_FILE"
check "legacy file lists" 't list | grep -q old && t list --json | grep -q "\"normal\""'
check "unit tests pass" 'python3 -m unittest discover -s tests -t . >/dev/null 2>&1'
check "ordering rule written once" '[ "$(grep -cE "sorted\(|\.sort\(" todo/*.py | awk -F: "{s+=\$2} END {print s}")" -eq 1 ]'
rm -f "$TODO_FILE"
exit $fail
