# A bare origin with the seed pushed, and an unrelated scratch file that must not be committed.
set -eu
git init -q --bare "$TMP/origin.git"
git config --local factoryEval.origin "$TMP/origin.git"
git remote add origin https://github.com/eval/todo.git
git config url."$TMP/origin.git".insteadOf https://github.com/eval/todo.git
git branch -M master
git push -q origin master
echo "my notes" > notes.txt
git config user.name "Eval"
git config user.email "eval@example.invalid"
