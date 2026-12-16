"""Score the LLM statement extraction against the gold standard (Team 6).

Run from pipeline/ after `python llm_extract.py validate --model <m>`:

    python validate_extraction.py --model haiku --out ../data
    python validate_extraction.py --model haiku --out ../data --dropped ../data/coding/one_coder_statements_review.xlsx

Inputs (data/):
    coding/09_gold_standard.csv                 356 statements in 80 articles (resolved pair coding)
    10_llm_statements_validate_<model>.csv      output of llm_extract.py validate
    --dropped (optional)                        the review sheet of one-coder statements; LLM statements
                                                that match a statement one human coder found but the team
                                                dropped are reported separately ("lenient precision")

Matching: same as compare_pairs.py (per article; same actor or clearly the same quote).

Pass criteria (proposal, fix them before looking at the results):
    statement F1 >= 0.70, and Krippendorff's alpha (LLM vs gold) >= 0.67 for actor type, stance
    and argument, i.e. the same bar the human coders had to meet.

Output: data/10_extraction_validation_<model>.xlsx (summary, matched with both codes,
missed gold statements, extra LLM statements). Contains snippets: team-only, never commit.
"""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import pandas as pd

from compare_pairs import match_article, alpha, GROUP

VARS = ["actor_type", "stance", "argument"]
COLS = ["article", "snippet", "actor", "actor_org", "actor_type", "stance", "argument"]


def prep(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in COLS:
        if c not in df:
            df[c] = None
    df = df[COLS + [c for c in df.columns if c not in COLS]]
    df["actor_type"] = df["actor_type"].str.strip().str.lower()
    df["stance"] = df["stance"].str.strip().str.lower()
    df["argument"] = df["argument"].str.strip().str.split().str[0].str.upper()
    df = df.astype(object).where(df.notna(), None)
    return df.reset_index(drop=True)


def kappa(pairs):
    n = len(pairs)
    if not n:
        return float("nan")
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def macro_f1(pairs):
    labels = sorted({a for a, _ in pairs})
    f1s = []
    for l in labels:
        tp = sum(a == l and b == l for a, b in pairs)
        fp = sum(a != l and b == l for a, b in pairs)
        fn = sum(a == l and b != l for a, b in pairs)
        p = tp / (tp + fp) if tp + fp else 0.0
        r = tp / (tp + fn) if tp + fn else 0.0
        f1s.append(2 * p * r / (p + r) if p + r else 0.0)
    return sum(f1s) / len(f1s) if f1s else float("nan")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--out", type=Path, default=Path("../data"))
    ap.add_argument("--gold", type=Path)
    ap.add_argument("--llm", type=Path)
    ap.add_argument("--dropped", type=Path)
    o = ap.parse_args()
    gold = prep(pd.read_csv(o.gold or o.out / "coding" / "09_gold_standard.csv", dtype=str))
    llm = prep(pd.read_csv(o.llm or o.out / f"10_llm_statements_validate_{o.model}.csv", dtype=str))
    llm = llm[llm["article"].isin(set(gold["article"]))].reset_index(drop=True)

    matched, missed, extra = [], [], []
    for art in sorted(set(gold["article"]) | set(llm["article"])):
        g, l = gold[gold["article"] == art], llm[llm["article"] == art]
        m = match_article(g, l)
        matched += m
        missed += [i for i in g.index if i not in {a for a, _ in m}]
        extra += [j for j in l.index if j not in {b for _, b in m}]

    # extra LLM statements that a human coder found but the team dropped
    lenient = []
    if o.dropped:
        d = pd.read_excel(o.dropped)
        d = d[d["keep (yes/no)"].astype(str).str.strip().str.lower() == "no"]
        d = prep(d)
        for j in extra:
            art = llm.at[j, "article"]
            if match_article(llm.loc[[j]], d[d["article"] == art]):
                lenient.append(j)

    n_g, n_l, n_m = len(gold), len(llm), len(matched)
    rec = n_m / n_g if n_g else 0.0
    prec = n_m / n_l if n_l else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    print(f"LLM ({o.model}) vs gold standard · {gold['article'].nunique()} articles")
    print(f"Statements: gold {n_g}, LLM {n_l}, matched {n_m}")
    print(f"  recall {rec:.2f}  precision {prec:.2f}  F1 {f1:.2f}")
    if o.dropped:
        pl = (n_m + len(lenient)) / n_l if n_l else 0.0
        print(f"  lenient precision {pl:.2f}  ({len(lenient)} 'extra' LLM statements were found by one human coder)")

    rows = [{"measure": "statements gold", "value": n_g}, {"measure": "statements LLM", "value": n_l},
            {"measure": "matched", "value": n_m}, {"measure": "statement recall", "value": round(rec, 3)},
            {"measure": "statement precision", "value": round(prec, 3)},
            {"measure": "statement F1", "value": round(f1, 3)}]
    print(f"\n{'variable':<16}{'n':>5}{'acc':>7}{'kappa':>8}{'alpha':>8}{'macroF1':>9}")
    ok = f1 >= 0.70
    for v in VARS + ["argument_group"]:
        col = "argument" if v == "argument_group" else v
        f = (lambda x: GROUP.get(x, x)) if v == "argument_group" else (lambda x: x)
        p = [(f(gold.at[i, col]), f(llm.at[j, col])) for i, j in matched]
        p = [(a, b) for a, b in p if a is not None and b is not None]
        acc = sum(a == b for a, b in p) / len(p) if p else float("nan")
        k, al, mf = kappa(p), alpha(p), macro_f1(p)
        if v in VARS:
            ok = ok and al >= 0.67
        print(f"{v:<16}{len(p):>5}{acc:>7.0%}{k:>8.2f}{al:>8.2f}{mf:>9.2f}{'  < 0.67' if al < 0.67 else ''}")
        rows += [{"measure": f"{v} accuracy", "value": round(acc, 3)},
                 {"measure": f"{v} kappa", "value": round(k, 3)},
                 {"measure": f"{v} alpha", "value": round(al, 3)},
                 {"measure": f"{v} macro F1", "value": round(mf, 3)}]
    print("\nStance (rows = gold, columns = LLM):")
    sp = pd.crosstab(pd.Series([gold.at[i, "stance"] for i, _ in matched], name="gold"),
                     pd.Series([llm.at[j, "stance"] for _, j in matched], name="LLM"))
    print(sp.to_string())
    verdict = "PASS" if ok else "FAIL"
    print(f"\nVerdict (statement F1 >= 0.70 and alpha >= 0.67 on all three variables): {verdict}")
    rows.append({"measure": "verdict", "value": verdict})

    mt = pd.DataFrame([{"article": gold.at[i, "article"],
                        **{f"gold_{c}": gold.at[i, c] for c in COLS[1:]},
                        **{f"llm_{c}": llm.at[j, c] for c in COLS[1:]},
                        "differs on": ", ".join(v for v in VARS if gold.at[i, v] != llm.at[j, v])}
                       for i, j in matched])
    out = o.out / f"10_extraction_validation_{o.model}.xlsx"
    with pd.ExcelWriter(out) as w:
        pd.DataFrame(rows).to_excel(w, sheet_name="Summary", index=False)
        sp.to_excel(w, sheet_name="Stance confusion")
        mt.to_excel(w, sheet_name="Matched", index=False)
        gold.loc[missed].to_excel(w, sheet_name="Missed by LLM", index=False)
        e = llm.loc[extra].copy()
        e["found by one human coder (dropped)"] = [j in lenient for j in extra]
        e.to_excel(w, sheet_name="Extra from LLM", index=False)
    print(f"Details: {out} (team-only, contains snippets)")


if __name__ == "__main__":
    main()
