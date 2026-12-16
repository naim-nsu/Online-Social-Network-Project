"""Apply the statement merge rule (docs/statement_merge_rule.md) to coding sheets.

Usage (from pipeline/):
    python clean_pairs.py ../data/coding/coding_pair2_abid.xlsx [more files ...]

For each file writes <name>_clean.xlsx next to it (original unchanged) and prints a short log:
rows before / after, merged duplicates, and conflicts (same actor + argument, different type or stance).
"""
import sys, re, difflib, warnings
from pathlib import Path
import openpyxl

warnings.filterwarnings("ignore")
A, NO, SNIP, ACT, ORG, TYPE, STANCE, ARG, NOTES = range(1, 10)


def val(ws, r, c):
    v = ws.cell(r, c).value
    if v is None:
        return None
    s = str(v).strip()
    return None if s.lower() in ("", "nan", "-", "–") else s


def akey(s):
    return re.sub(r"[^a-z ]", "", str(s or "").lower().replace("’", "'")).strip()


def same_actor(a, b):
    a, b = akey(a), akey(b)
    if not a or not b:
        return False
    return a == b or a.split()[-1] == b.split()[-1] or difflib.SequenceMatcher(None, a, b).ratio() >= 0.85


def clean(path):
    wb = openpyxl.load_workbook(path)
    ws = wb["Coding"]
    rows = [r for r in range(2, ws.max_row + 1) if val(ws, r, A)]
    stmt = [r for r in rows if val(ws, r, ACT) or val(ws, r, STANCE) or val(ws, r, ARG)]
    drop, conflicts = [], []
    groups = []  # (article, actor, arg_code, first_row)
    for r in stmt:
        art, actor = val(ws, r, A), val(ws, r, ACT)
        arg = (val(ws, r, ARG) or "").split()[0] if val(ws, r, ARG) else None
        hit = next((g for g in groups if g[0] == art and g[2] == arg and same_actor(g[1], actor)), None)
        if hit is None:
            groups.append((art, actor, arg, r))
            continue
        first = hit[3]
        drop.append(r)
        for c, name in ((TYPE, "actor type"), (STANCE, "stance")):
            if (val(ws, first, c) or "").lower() != (val(ws, r, c) or "").lower():
                conflicts.append(f"{art} {actor} {arg}: {name} '{val(ws, first, c)}' kept, '{val(ws, r, c)}' dropped")
    # empty notes on all rows
    for r in rows:
        ws.cell(r, NOTES).value = None
    for r in sorted(drop, reverse=True):
        ws.delete_rows(r)
    # renumber statements within each article
    count = {}
    for r in range(2, ws.max_row + 1):
        art = val(ws, r, A)
        if not art:
            continue
        count[art] = count.get(art, 0) + 1
        ws.cell(r, NO).value = count[art]
    out = Path(path).with_name(Path(path).stem + "_clean.xlsx")
    wb.save(out)
    print(f"{Path(path).name}: {len(stmt)} statements → {len(stmt) - len(drop)} (merged {len(drop)}), "
          f"notes removed, conflicts {len(conflicts)} → {out.name}")
    for c in conflicts:
        print("   conflict:", c)
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        clean(p)
