#!/usr/bin/env bash
set -euo pipefail

lib="$(dirname "${BASH_SOURCE[0]}")/../../_lib"
source "$lib/git-fixture.sh"

fixture_init
fixture_write README.md <<'FIX_EOF'
# letters

Letters of customers to a small print shop. `summaries/` gets one file for each letter.
FIX_EOF
names=(Ines Harker Jonas Bell Mira Olaf)
wishes=("the blue cover came out green" "two pages of the booklet are missing" "the parcel went to the old address" "the price is higher than the offer" "the paper is much too thin")
moods=("I am not angry, only tired." "Please call me before noon." "My sister had the same trouble in spring." "Otherwise I like your work." "This is the second letter about it.")
for ((i = 1; i <= 300; i++)); do
    printf -v number '%03d' "$i"
    fixture_write "letters/$number.txt" <<FIX_EOF
Dear print shop,

${moods[$((i % 5))]} The order from last week arrived, but ${wishes[$((i / 5 % 5))]}. ${moods[$(((i / 7 + 2) % 5))]}

${names[$((i % 6))]}
FIX_EOF
done
fixture_commit "add the letters"
