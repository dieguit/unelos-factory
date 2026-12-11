# Ana's PR 9 is on origin (branch and pull ref); the local checkout stays on master with scratch notes.
set -eu
git config user.name "Ana"
git config user.email "ana@example.invalid"
git init -q --bare "$TMP/origin.git"
git config --local factoryEval.origin "$TMP/origin.git"
git remote add origin https://github.com/eval/todo.git
git config url."$TMP/origin.git".insteadOf https://github.com/eval/todo.git
git branch -M master
git stash -q
git push -q origin master
git checkout -qb sort-list
git stash pop -q
git commit -qam "feat: list todos alphabetically"
git push -q origin sort-list sort-list:refs/pull/9/head
git checkout -q master
git branch -qD sort-list
echo "my notes" > notes.txt
