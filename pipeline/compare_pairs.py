"""Compare the two coders of one double-coding pair (codebook v2, coders find statements themselves).

Run from pipeline/ (one call per pair):
    python compare_pairs.py ../data/coding/coding_pair2_abid.xlsx ../data/coding/coding_pair2_adnan.xlsx
    python compare_pairs.py A.xlsx B.xlsx --names Abid Adnan --out ../data/coding/pair2_resolution.xlsx

What it does
1. Reads the 'Coding' sheet of both files. Rows without actor and codes (e.g. snippet 'none')
   are treated as "no statement in this article".
2. Matches statements within each article: same actor (last name / organisation / close spelling)
   or clearly the same quote (>= 60% word overlap). Best matches first (Hungarian assignment).
3. Prints statement-finding agreement and, on the matched statements, % agreement and
   Krippendorff's alpha (nominal) for actor type, stance and argument (+ argument fallback groups).
4. Writes <pair>_resolution.xlsx: one row per statement (agreed, disagreed, or found by one coder
   only) with both coders' codes side by side and empty 'final_' columns for the resolution call.
   The resolved file becomes the gold standard. It contains snippets, so it is git-ignored
   (coding_*.xlsx / *_resolution.xlsx): never commit it.
"""
import sys, re, difflib, itertools, warnings, argparse
from collections import Counter
import pandas as pd

warnings.filterwarnings("ignore")
COLS = ["article", "no", "snippet", "actor", "actor_org", "actor_type", "stance", "argument", "notes"]
GROUP = {'A0': 'none', 'A1': 'risk', 'A2': 'risk', 'A3': 'risk', 'A4': 'harms & power', 'A5': 'harms & power',
         'A6': 'economy & benefits', 'A7': 'economy & benefits', 'A8': 'race', 'A9': 'overhyped', 'A10': 'governance'}
STOP = set("the and that this with for are was were have has from they their will would could should its it's not but"
           " about into than them been more what which when who our your his her said says".split())


def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    s = str(v).strip()
    return None if s.lower() in ("", "nan", "none", "-", "–") else s


def load(path):
    d = pd.read_excel(path, sheet_name="Coding")
    d = d.iloc[:, :9]
    d.columns = COLS
    d = d[d["article"].notna()].copy()
    for c in COLS[2:]:
        d[c] = d[c].map(clean).astype(object)
        d[c] = d[c].where(d[c].notna(), None)
    d["argument"] = d["argument"].map(lambda x: x.split()[0] if isinstance(x, str) else None)
    for c in ["actor_type", "stance"]:
        d[c] = d[c].map(lambda x: x.lower() if isinstance(x, str) else None)
    # a statement needs an actor or at least one code; 'none' rows mark articles without statements
    d = d[d["actor"].notna() | d["stance"].notna() | d["argument"].notna()]
    return d.reset_index(drop=True)


def words(s):
    return {w for w in re.findall(r"[a-z]{3,}", str(s or "").lower()) if w not in STOP}


def akey(s):
    return re.sub(r"[^a-z ]", "", str(s or "").lower().replace("’", "'")).strip()


def same_actor(r, s):
    a, b = akey(r.actor), akey(s.actor)
    if not a or not b:
        return False
    if a == b or a.split()[-1] == b.split()[-1]:
        return True
    if difflib.SequenceMatcher(None, a, b).ratio() >= 0.85:
        return True
    # "Anthropic" vs "Anthropic (Jack Clark)", or person vs. their org written as actor
    for x, y in ((a, b), (b, a)):
        if len(x) >= 4 and x in y:
            return True
    oa, ob = akey(r.actor_org), akey(s.actor_org)
    return bool(oa and oa == b) or bool(ob and ob == a)


def overlap(r, s):
    x, y = words(r.snippet), words(s.snippet)
    return len(x & y) / max(1, min(len(x), len(y)))


def match_article(x, y):
    """Return list of (i, j) index pairs, best matches first."""
    cand = []
    for i, r in x.iterrows():
        for j, s in y.iterrows():
            ov = overlap(r, s)
            sa = same_actor(r, s)
            if sa or ov >= 0.6:
                cand.append((2 * sa + ov, i, j))
    try:
        import numpy as np
        from scipy.optimize import linear_sum_assignment
        if not cand:
            return []
        rows = sorted({i for _, i, _ in cand}); cols = sorted({j for _, _, j in cand})
        M = np.zeros((len(rows), len(cols)))
        for sc, i, j in cand:
            M[rows.index(i), cols.index(j)] = sc
        ri, ci = linear_sum_assignment(-M)
        return [(rows[a], cols[b]) for a, b in zip(ri, ci) if M[a, b] > 0]
    except ImportError:  # greedy fallback without scipy
        cand.sort(reverse=True); ui, uj, out = set(), set(), []
        for _, i, j in cand:
            if i not in ui and j not in uj:
                ui.add(i); uj.add(j); out.append((i, j))
        return out


def alpha(pairs):
    """Nominal Krippendorff's alpha for two coders, no missing values in a unit."""
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    if not pairs:
        return float("nan")
    n_c = Counter(v for p in pairs for v in p)
    n = 2 * len(pairs)
    Do = 2 * sum(a != b for a, b in pairs)
    De = sum(n_c[a] * n_c[b] for a in n_c for b in n_c if a != b) / (n - 1)
    return 1.0 if De == 0 else 1 - Do / De


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file_a"); ap.add_argument("file_b")
    ap.add_argument("--names", nargs=2)
    ap.add_argument("--out")
    o = ap.parse_args()
    guess = lambda p: (re.search(r"pair\d_([a-z]+)", p.lower()) or re.search(r"([a-z]+)\.xlsx", p.lower())).group(1).capitalize()
    na, nb = o.names or (guess(o.file_a), guess(o.file_b))
    pair = (re.search(r"(pair\d)", o.file_a.lower()) or [None, "pair"])[1]
    out = o.out or f"{pair}_resolution.xlsx"

    A, B = load(o.file_a), load(o.file_b)
    arts = sorted(set(A.article) | set(B.article), key=lambda s: (s[0], int(re.sub(r"\D", "", s) or 0)))
    matched, onlyA, onlyB = [], [], []
    for art in arts:
        x, y = A[A.article == art], B[B.article == art]
        m = match_article(x, y)
        matched += m
        onlyA += [i for i in x.index if i not in {a for a, _ in m}]
        onlyB += [j for j in y.index if j not in {b for _, b in m}]

    total = len(matched) + len(onlyA) + len(onlyB)
    print(f"{pair}: {na} vs {nb} · {len(arts)} articles")
    print(f"Statements found: {na} {len(A)}, {nb} {len(B)} · matched {len(matched)} · only {na} {len(onlyA)} · only {nb} {len(onlyB)}")
    print(f"Statement-finding agreement (matched / all distinct statements): {len(matched) / max(1, total):.0%}\n")
    print(f"{'variable':<16}{'units':>6}{'agree':>8}{'alpha':>8}")
    for var in ["actor_type", "stance", "argument", "argument_group"]:
        col = "argument" if var == "argument_group" else var
        f = (lambda v: GROUP.get(v, v)) if var == "argument_group" else (lambda v: v)
        p = [(f(A.at[i, col]), f(B.at[j, col])) for i, j in matched]
        p = [(a, b) for a, b in p if a is not None and b is not None]
        ag = sum(a == b for a, b in p) / max(1, len(p))
        al = alpha(p)
        print(f"{var:<16}{len(p):>6}{ag:>8.0%}{al:>8.2f}{'  < 0.67' if al < 0.67 else ''}")

    def side(df, i, n):
        if i is None:
            return {f"{c}_{n}": None for c in ["snippet", "actor", "actor_type", "stance", "argument", "notes"]}
        r = df.loc[i]
        return {f"{c}_{n}": r[c] for c in ["snippet", "actor", "actor_type", "stance", "argument", "notes"]}

    rows = []
    for i, j in matched:
        diff = [v for v in ["actor_type", "stance", "argument"] if A.at[i, v] != B.at[j, v]]
        rows.append({"article": A.at[i, "article"], "status": "disagree: " + ", ".join(diff) if diff else "agree",
                     **side(A, i, na), **side(B, j, nb)})
    rows += [{"article": A.at[i, "article"], "status": f"only {na}", **side(A, i, na), **side(B, None, nb)} for i in onlyA]
    rows += [{"article": B.at[j, "article"], "status": f"only {nb}", **side(A, None, na), **side(B, j, nb)} for j in onlyB]
    res = pd.DataFrame(rows)
    order = {"disagree": 0, "only": 1, "agree": 2}
    res["_a"] = res.article.map(arts.index)
    res["_s"] = res.status.map(lambda s: order[s.split(":")[0].split()[0]])
    res = res.sort_values(["_a", "_s"]).drop(columns=["_a", "_s"])
    for c in ["keep (yes/no)", "final_actor", "final_actor_type", "final_stance", "final_argument", "resolution_note"]:
        res[c] = None
    # agreed statements: pre-fill finals so the call only needs to look at the rest
    ag = res.status == "agree"
    res.loc[ag, "keep (yes/no)"] = "yes"
    res.loc[ag, "final_actor"] = res.loc[ag, f"actor_{na}"]
    for v in ["actor_type", "stance", "argument"]:
        res.loc[ag, f"final_{v}"] = res.loc[ag, f"{v}_{na}"]
    summ = pd.DataFrame({"what": ["pair", "coders", "articles", f"statements {na}", f"statements {nb}", "matched",
                                  f"only {na}", f"only {nb}", "to discuss (disagree + only)"],
                         "value": [pair, f"{na} / {nb}", len(arts), len(A), len(B), len(matched), len(onlyA), len(onlyB),
                                   int((~ag).sum())]})
    with pd.ExcelWriter(out) as w:
        summ.to_excel(w, sheet_name="Summary", index=False)
        res.to_excel(w, sheet_name="Resolution", index=False)
    print(f"\n{int((~ag).sum())} rows to discuss (disagreements + one-coder statements) → {out}")
    print("Fill 'keep' and the final_ columns for those rows; agreed rows are pre-filled.")


if __name__ == "__main__":
    main()
