"""Compare two pilot coding sheets (codebook v1).

Run from the folder that holds both sheets:
    python compare_pilot.py coding_pilot_naim.xlsx coding_pilot_adnan.xlsx

Prints how many statements each coder found, how many match (same article + same actor),
agreement and Cohen's kappa for actor type, stance and argument on the matched statements,
and writes pilot_disagreements.xlsx with every mismatch for the discussion.
"""
import sys, re, difflib
import pandas as pd

COLS = ["article", "no", "snippet", "actor", "actor_org", "actor_type", "stance", "argument", "notes"]


def load(path):
    df = pd.read_excel(path, sheet_name="Coding")
    df.columns = COLS
    df = df.dropna(subset=["article"])
    df = df[df["actor"].notna()]          # rows with "no statements" have no actor
    df["key"] = df["actor"].astype(str).str.lower().str.replace(r"[^a-z ]", "", regex=True).str.strip()
    return df.reset_index(drop=True)


def same_actor(a, b):
    if a == b:
        return True
    la, lb = a.split()[-1:], b.split()[-1:]
    return (la and la == lb) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.85


def kappa(x, y):
    x, y = list(x), list(y)
    n = len(x)
    if n == 0:
        return float("nan")
    po = sum(i == j for i, j in zip(x, y)) / n
    cats = set(x) | set(y)
    pe = sum((x.count(c) / n) * (y.count(c) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def main(f1, f2):
    a, b = load(f1), load(f2)
    n1 = f1.split("_")[-1].split(".")[0]
    n2 = f2.split("_")[-1].split(".")[0]
    pairs, used = [], set()
    for i, r in a.iterrows():
        for j, s in b[b["article"] == r["article"]].iterrows():
            if j not in used and same_actor(r["key"], s["key"]):
                pairs.append((i, j)); used.add(j); break
    m = pd.DataFrame([{**{f"{c}_{n1}": a.loc[i, c] for c in COLS}, **{f"{c}_{n2}": b.loc[j, c] for c in COLS}} for i, j in pairs])
    only1 = a.drop(index=[i for i, _ in pairs])
    only2 = b.drop(index=list(used))
    print(f"Statements: {n1} {len(a)}, {n2} {len(b)}; matched {len(m)}; only {n1} {len(only1)}; only {n2} {len(only2)}")
    print(f"Statement-finding agreement: {len(m) / max(1, len(m) + len(only1) + len(only2)):.0%}")
    rows = []
    for v in ["actor_type", "stance", "argument"]:
        x, y = m[f"{v}_{n1}"].astype(str), m[f"{v}_{n2}"].astype(str)
        rows.append((v, f"{(x == y).mean():.0%}" if len(m) else "-", f"{kappa(x, y):.2f}" if len(m) else "-"))
    print(pd.DataFrame(rows, columns=["variable", "agreement", "kappa"]).to_string(index=False))
    with pd.ExcelWriter("pilot_disagreements.xlsx") as w:
        dis = m[(m[f"actor_type_{n1}"] != m[f"actor_type_{n2}"]) | (m[f"stance_{n1}"] != m[f"stance_{n2}"]) | (m[f"argument_{n1}"] != m[f"argument_{n2}"])]
        dis.to_excel(w, sheet_name="Matched, codes differ", index=False)
        only1.drop(columns="key").to_excel(w, sheet_name=f"Only {n1}", index=False)
        only2.drop(columns="key").to_excel(w, sheet_name=f"Only {n2}", index=False)
    print("Wrote pilot_disagreements.xlsx")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
