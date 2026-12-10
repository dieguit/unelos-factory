# The PR branch is pushed and checked out; origin master holds the seed.
set -eu
git config user.name "Eval"
git config user.email "eval@example.invalid"
git init -q --bare "$TMP/origin.git"
git config --local factoryEval.origin "$TMP/origin.git"
git remote add origin https://github.com/eval/todo.git
git config url."$TMP/origin.git".insteadOf https://github.com/eval/todo.git
git branch -M master
git push -q origin master
git checkout -qb fix/done-index
git commit -qam "fix: reject todo done indexes below 1"
git push -qu origin fix/done-index
