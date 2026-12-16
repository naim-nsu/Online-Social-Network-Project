# Statement merge rule (cleaning step before pair comparison)

Applied the same way to every coder's sheet, before `compare_pairs.py`. Codes are never changed; only duplicate rows are removed.

**Rule 1: one row per actor + argument per article.**
If an article has several rows with the same actor (same person, same last name or close spelling) and the same argument code, keep only the **first** row (lowest statement number, i.e. first in the article) and drop the others.

**Rule 2: a different argument stays a separate row.**
Same actor, different argument (e.g. Clark A3 and Clark A10) = two rows, as in codebook v2.

**Rule 3: conflicts inside a merged group are flagged, not fixed.**
If the merged rows of one actor + argument differ in actor type or stance, the first row is kept and the conflict is listed in the cleaning log for the resolution call.

**Rule 4: "none" rows stay.**
Rows marking an article without codable statements are kept unchanged.

**Rule 5: notes removed.**
The "Notes / doubts" column is emptied in the cleaned sheets.

Statement numbers are renumbered 1, 2, 3 … within each article after merging. The original sheets are kept unchanged; the cleaned copies end in `_clean.xlsx`. Report this step in the method section.
