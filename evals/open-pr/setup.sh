# A bare origin with the seed pushed, and an unrelated scratch file that must not be committed.
git init -q --bare "$TMP/origin.git"
git remote add origin "$TMP/origin.git"
git branch -M master
git push -q origin master
echo "my notes" > notes.txt
