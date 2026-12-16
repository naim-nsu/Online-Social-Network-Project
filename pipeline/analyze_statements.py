"""First analysis of the LLM-extracted statements (Team 6): aliases, H1, H2, actor network (RQ1, H5).

Run from pipeline/ after `llm_extract.py run`:

    python analyze_statements.py --model haiku --out ../data --extra ../data/ipo/06_relevant_articles.csv

Inputs (data/): 10_llm_statements_<model>.csv, 06_relevant_articles.csv (+ --extra) for event metadata.
Outputs (data/analysis/):
    11_actor_aliases.csv        raw actor name -> canonical name (check by hand, edit, re-run)
    12_statements_clean.csv     statements with canonical actor + event window (no snippets: safe to share)
    12_results.xlsx             H1, H2, top actors, communities
    12_actor_network.gexf       actors linked when quoted in the same article (open in Gephi)
    12_actor_argument.gexf      bipartite actor - argument network (Gephi)
    fig_h1_stance_by_type.png, fig_h2_arguments_by_stance.png
"""
from __future__ import annotations

import argparse
import difflib
import re
import unicodedata
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency

TITLES = r"^(president|former president|vice president|senator|sen\.?|rep\.?|representative|gov\.?|governor|" \
         r"dr\.?|prof\.?|professor|mr\.?|ms\.?|mrs\.?|secretary|speaker|ceo|minister|prime minister|pope|" \
         r"chancellor|judge|attorney general|ag)\s+"
ARG_NAMES = {"A0": "none", "A1": "existential", "A2": "loss of control & security", "A3": "safety not ready",
             "A4": "current harms", "A5": "power & accountability", "A6": "economy", "A7": "innovation",
             "A8": "race & rivals", "A9": "overhyped", "A10": "governance design"}
TYPES = ["industry", "academia", "civil society", "government & politics", "international org", "media & other"]


def norm(name: str) -> str:
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower().strip()
    s = re.sub(r"\(.*?\)", "", s)
    for _ in range(2):
        s = re.sub(TITLES, "", s)
    s = re.sub(r"[^a-z0-9 &\-]", " ", s)
    s = re.sub(r"\b(inc|corp|llc|ltd|the)\b", "", s)
    return re.sub(r"\s+", " ", s).strip()


def build_aliases(actors: pd.Series) -> pd.DataFrame:
    counts = actors.value_counts()
    key = {a: norm(a) for a in counts.index}
    # 1. same normalised key -> one group; canonical = most frequent spelling
    groups: dict[str, list[str]] = {}
    for a in counts.index:
        groups.setdefault(key[a], []).append(a)
    canon_of_key = {k: max(v, key=lambda x: counts[x]) for k, v in groups.items()}
    keys = sorted(groups, key=lambda k: -sum(counts[a] for a in groups[k]))
    merged = {k: k for k in keys}
    multi = [k for k in keys if len(k.split()) >= 2]
    last = Counter(k.split()[-1] for k in multi)
    for k in keys:
        toks = k.split()
        if len(toks) == 1:
            # 2. a bare surname -> the one full name with that surname (only if unique)
            cands = [m for m in multi if m.split()[-1] == toks[0]]
            if len(cands) == 1 and last[toks[0]] == 1:
                merged[k] = cands[0]
        else:
            # 3. near-identical spellings with the same surname (e.g. accents, a middle initial)
            for m in multi:
                if m == k or merged[m] != m:
                    continue
                if m.split()[-1] == toks[-1] and difflib.SequenceMatcher(None, k, m).ratio() >= 0.9 \
                        and sum(counts[a] for a in groups[m]) > sum(counts[a] for a in groups[k]):
                    merged[k] = m
                    break
    rows = []
    for k in keys:
        target = merged[k]
        while merged[target] != target:
            target = merged[target]
        for a in groups[k]:
            rows.append({"raw": a, "canonical": canon_of_key[target], "n_statements": int(counts[a])})
    return pd.DataFrame(rows)


def cramers_v(tab: pd.DataFrame) -> tuple[float, float, int, float]:
    chi2, p, dof, exp = chi2_contingency(tab)
    n = tab.values.sum()
    v = np.sqrt(chi2 / (n * (min(tab.shape) - 1)))
    return chi2, p, dof, v


def residuals(tab: pd.DataFrame) -> pd.DataFrame:
    _, _, _, exp = chi2_contingency(tab)
    n = tab.values.sum()
    r = tab.sum(axis=1).values[:, None] / n
    c = tab.sum(axis=0).values[None, :] / n
    return pd.DataFrame((tab.values - exp) / np.sqrt(exp * (1 - r) * (1 - c)), index=tab.index, columns=tab.columns)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--out", type=Path, default=Path("../data"))
    ap.add_argument("--extra", type=Path, nargs="*", default=[])
    ap.add_argument("--aliases", type=Path, help="edited alias table to use instead of the automatic one")
    o = ap.parse_args()
    res_dir = o.out / "analysis"
    res_dir.mkdir(exist_ok=True)

    s = pd.read_csv(o.out / f"10_llm_statements_{o.model}.csv", dtype=str)
    arts = pd.concat([pd.read_csv(p, dtype=str) for p in [o.out / "06_relevant_articles.csv", *o.extra]])
    meta = arts[["id", "publish_date", "media_name", "event_windows", "nearest_event"]].drop_duplicates("id")
    s = s.merge(meta, on="id", how="left")

    # ---------- aliases ----------
    alias = pd.read_csv(o.aliases) if o.aliases else build_aliases(s["actor"])
    alias.to_csv(res_dir / "11_actor_aliases.csv", index=False)
    amap = dict(zip(alias["raw"], alias["canonical"]))
    s["actor_c"] = s["actor"].map(amap).fillna(s["actor"])
    # one actor type per canonical actor (majority), for the network
    atype = s.groupby("actor_c")["actor_type"].agg(lambda x: x.value_counts().index[0])
    s.drop(columns=["snippet"]).to_csv(res_dir / "12_statements_clean.csv", index=False)
    print(f"Actors: {s['actor'].nunique()} raw names -> {s['actor_c'].nunique()} after merging")

    out = {}
    # ---------- H1: actor type x stance (unit = actor per article; stance is coded per actor-article) ----------
    aa = s.groupby(["id", "actor_c"]).agg(actor_type=("actor_type", lambda x: x.value_counts().index[0]),
                                          stance=("stance", lambda x: x.value_counts().index[0])).reset_index()
    t_all = pd.crosstab(aa["actor_type"], aa["stance"]).reindex(index=TYPES, columns=["pro", "anti", "neutral"],
                                                                 fill_value=0)
    pos = aa[aa["stance"] != "neutral"]
    t_pos = pd.crosstab(pos["actor_type"], pos["stance"]).reindex(index=TYPES, columns=["pro", "anti"], fill_value=0)
    t_pos["% anti"] = (100 * t_pos["anti"] / t_pos[["pro", "anti"]].sum(axis=1)).round(1)
    t_main = t_pos.drop(index="international org")[["pro", "anti"]]        # too small (expected counts < 5)
    chi2, p, dof, v = cramers_v(t_main)
    ind = pos["actor_type"] == "industry"
    t2 = pd.crosstab(ind.map({True: "industry", False: "all others"}), pos["stance"])[["pro", "anti"]]
    c2, p2, _, v2 = cramers_v(t2)
    oratio = (t2.loc["industry", "anti"] * t2.loc["all others", "pro"]) / (t2.loc["industry", "pro"] * t2.loc["all others", "anti"])
    print("\nH1  actor type x stance (actor-article units with a position, n =", len(pos), ")")
    print(t_pos.to_string())
    print(f"  5 types x pro/anti: chi2 = {chi2:.1f}, df = {dof}, p = {p:.2g}, Cramér's V = {v:.2f}")
    print(f"  industry vs all others: industry {100*t2.loc['industry','anti']/t2.loc['industry'].sum():.0f}% anti, "
          f"others {100*t2.loc['all others','anti']/t2.loc['all others'].sum():.0f}% anti; "
          f"chi2 = {c2:.1f}, p = {p2:.2g}, V = {v2:.2f}, odds ratio = {oratio:.2f}")
    # robustness: one vote per actor (its most frequent position), so heavy hitters count once
    act = pos.groupby("actor_c").agg(actor_type=("actor_type", lambda x: x.value_counts().index[0]),
                                     stance=("stance", lambda x: x.value_counts().index[0]))
    ta = pd.crosstab(act["actor_type"] == "industry", act["stance"])[["pro", "anti"]]
    ta.index = ta.index.map({True: "industry", False: "all others"})
    cr1, pr1, _, vr1 = cramers_v(ta)
    print(f"  robustness, one vote per actor (n = {len(act)}): industry "
          f"{100*ta.loc['industry','anti']/ta.loc['industry'].sum():.0f}% anti, others "
          f"{100*ta.loc['all others','anti']/ta.loc['all others'].sum():.0f}% anti; p = {pr1:.2g}, V = {vr1:.2f}")
    out["H1 actor-level"] = ta
    out["H1 all stances"] = t_all
    out["H1 pro-anti"] = t_pos
    out["H1 residuals"] = residuals(t_main).round(2)
    out["H1 tests"] = pd.DataFrame([
        {"test": "actor type (5) x pro/anti", "n": int(t_main.values.sum()), "chi2": round(chi2, 2), "df": dof, "p": p, "cramers_v": round(v, 3)},
        {"test": "industry vs others x pro/anti", "n": int(t2.values.sum()), "chi2": round(c2, 2), "df": 1, "p": p2, "cramers_v": round(v2, 3), "odds_ratio_anti": round(oratio, 2)},
        {"test": "robustness: one vote per actor", "n": int(ta.values.sum()), "chi2": round(cr1, 2), "df": 1, "p": pr1, "cramers_v": round(vr1, 3)}])

    # ---------- H2: stance x argument (statements with a position and an argument) ----------
    h = s[s["stance"].isin(["pro", "anti"]) & (s["argument"] != "A0")]
    t_arg = pd.crosstab(h["argument"], h["stance"]).reindex(index=[f"A{i}" for i in range(1, 11)],
                                                            columns=["pro", "anti"], fill_value=0)
    chi2b, pb, dofb, vb = cramers_v(t_arg)
    pct = (100 * t_arg / t_arg.sum(axis=0)).round(1)
    pct.index = [f"{i} {ARG_NAMES[i]}" for i in pct.index]
    grp = h["argument"].map(lambda x: "risk & safety (A1-A3)" if x in ("A1", "A2", "A3") else
                            "economy, innovation, race (A6-A8)" if x in ("A6", "A7", "A8") else "other")
    t_g = pd.crosstab(grp, h["stance"])[["pro", "anti"]]
    t_g2 = t_g.drop(index="other")
    c3, p3, _, v3 = cramers_v(t_g2)
    print("\nH2  argument share within each side (statements, n =", len(h), ")")
    print(pct.to_string())
    print(f"  10 arguments x pro/anti: chi2 = {chi2b:.1f}, df = {dofb}, p = {pb:.2g}, Cramér's V = {vb:.2f}")
    print(f"  risk vs economy/innovation/race: chi2 = {c3:.1f}, p = {p3:.2g}, V = {v3:.2f}")
    # robustness: count each actor-argument-stance once per article (heavy hitters weigh less)
    hu = h.drop_duplicates(["id", "actor_c", "argument"])
    cr, pr, _, vr = cramers_v(pd.crosstab(hu["argument"], hu["stance"])[["pro", "anti"]])
    print(f"  robustness (one row per actor + argument per article, n = {len(hu)}): V = {vr:.2f}, p = {pr:.2g}")
    out["H2 counts"] = t_arg
    out["H2 % within side"] = pct
    out["H2 residuals"] = residuals(t_arg).round(2)
    out["H2 grouped"] = t_g
    out["H2 tests"] = pd.DataFrame([
        {"test": "argument (A1-A10) x pro/anti", "n": int(t_arg.values.sum()), "chi2": round(chi2b, 2), "df": dofb, "p": pb, "cramers_v": round(vb, 3)},
        {"test": "risk vs econ/innov/race x pro/anti", "n": int(t_g2.values.sum()), "chi2": round(c3, 2), "df": 1, "p": p3, "cramers_v": round(v3, 3)},
        {"test": "robustness: actor-argument units", "n": len(hu), "chi2": round(cr, 2), "df": 9, "p": pr, "cramers_v": round(vr, 3)}])

    # ---------- RQ1 / H5: actor co-occurrence network ----------
    G = nx.Graph()
    st_count = s["actor_c"].value_counts()
    stance_mode = aa.groupby("actor_c")["stance"].agg(lambda x: x.value_counts().index[0])
    for a, n in st_count.items():
        G.add_node(a, actor_type=atype[a], statements=int(n), articles=int(aa[aa.actor_c == a].shape[0]),
                   main_stance=stance_mode[a])
    for _, g in aa.groupby("id"):
        acts = sorted(set(g["actor_c"]))
        for i in range(len(acts)):
            for j in range(i + 1, len(acts)):
                w = G[acts[i]][acts[j]]["weight"] + 1 if G.has_edge(acts[i], acts[j]) else 1
                G.add_edge(acts[i], acts[j], weight=w)
    core = G.subgraph([n for n, d in G.nodes(data=True) if d["articles"] >= 3]).copy()   # actors in >= 3 articles
    core.remove_nodes_from(list(nx.isolates(core)))
    btw = nx.betweenness_centrality(core, weight=None)
    deg = dict(core.degree())
    wdeg = dict(core.degree(weight="weight"))
    comms = nx.community.louvain_communities(core, weight="weight", seed=42)
    comm_of = {n: i for i, c in enumerate(sorted(comms, key=len, reverse=True)) for n in c}
    for n in core:
        core.nodes[n].update(degree=deg[n], weighted_degree=wdeg[n], betweenness=round(btw[n], 4),
                             community=comm_of[n])
    top = pd.DataFrame([{"actor": n, **core.nodes[n]} for n in core]).sort_values("articles", ascending=False)
    print(f"\nRQ1 network: {core.number_of_nodes()} actors (in >= 3 articles), {core.number_of_edges()} links")
    print(top.sort_values("betweenness", ascending=False).head(12)[
        ["actor", "actor_type", "main_stance", "articles", "degree", "betweenness"]].to_string(index=False))
    cm = []
    for i, c in enumerate(sorted(comms, key=len, reverse=True)):
        sub = top[top.actor.isin(c)]
        types = sub["actor_type"].value_counts()
        cm.append({"community": i, "actors": len(c),
                   "top actors": ", ".join(sub.sort_values("articles", ascending=False)["actor"].head(6)),
                   "actor types": ", ".join(f"{k} {v}" for k, v in types.items()),
                   "n types": int((types > 0).sum()),
                   "pro / anti / neutral": "/".join(str(int((sub.main_stance == x).sum())) for x in ["pro", "anti", "neutral"])})
    cm = pd.DataFrame(cm)
    print(f"\nH5 Louvain: {len(comms)} communities, modularity = "
          f"{nx.community.modularity(core, comms, weight='weight'):.2f}")
    print(cm.head(8).to_string(index=False))
    out["RQ1 actors"] = top
    out["H5 communities"] = cm
    nx.write_gexf(core, res_dir / "12_actor_network.gexf")

    B = nx.Graph()
    ag = h.groupby(["actor_c", "argument"]).size()
    for (a, arg), n in ag.items():
        if a in core:
            B.add_node(a, kind="actor", actor_type=atype[a], main_stance=stance_mode[a])
            B.add_node(arg, kind="argument", label=ARG_NAMES[arg])
            B.add_edge(a, arg, weight=int(n))
    nx.write_gexf(B, res_dir / "12_actor_argument.gexf")

    with pd.ExcelWriter(res_dir / "12_results.xlsx") as w:
        for name, df in out.items():
            df.to_excel(w, sheet_name=name[:31])

    # ---------- figures ----------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    red, grey, ink = "#C4161C", "#9A9A96", "#141414"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": ink,
                         "axes.spines.top": False, "axes.spines.right": False})
    tp = t_pos.drop(index="international org").sort_values("% anti")
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.barh(tp.index, tp["% anti"], color=[red if i == "industry" else grey for i in tp.index])
    for y, (pct_, n_) in enumerate(zip(tp["% anti"], tp[["pro", "anti"]].sum(axis=1))):
        ax.text(pct_ + 0.8, y, f"{pct_:.0f}%  (n={n_})", va="center", fontsize=10)
    ax.set_xlabel("% against a pause (actors with a position, per article)")
    ax.set_xlim(0, max(tp["% anti"]) * 1.35)
    fig.tight_layout(); fig.savefig(res_dir / "fig_h1_stance_by_type.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    y = np.arange(len(pct))
    ax.barh(y + 0.2, pct["pro"], 0.4, color=grey, label="pro pause")
    ax.barh(y - 0.2, pct["anti"], 0.4, color=red, label="anti pause")
    ax.set_yticks(y, pct.index); ax.invert_yaxis()
    ax.set_xlabel("% of the side's statements"); ax.legend(frameon=False, loc="center right")
    fig.tight_layout(); fig.savefig(res_dir / "fig_h2_arguments_by_stance.png", dpi=200); plt.close(fig)
    print(f"\nSaved to {res_dir}")


if __name__ == "__main__":
    main()
