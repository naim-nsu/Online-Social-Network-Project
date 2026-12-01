"""Agreement for 2+ coders on pre-identified statements (codebook v2).
Usage: python compare_rel.py coding_rel1_naim.xlsx coding_rel1_adnan.xlsx coding_rel1_abid.xlsx [--out rel1_disagreements.xlsx]
Krippendorff's alpha (nominal) per variable; rows a coder marked 'no' count as missing for
actor_type / stance / argument. Also prints the argument alpha at the fallback group level."""
import sys, itertools, warnings, pandas as pd
from collections import Counter
warnings.filterwarnings('ignore')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
out = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else 'rel_disagreements.xlsx'
args = [a for a in args if a != out]
COLS = {'Codable? (yes/no)':'codable','Actor type':'actor_type','Stance':'stance','Argument':'argument'}
GROUP = {'A0':'none','A1':'risk','A2':'risk','A3':'risk','A4':'harms & power','A5':'harms & power',
         'A6':'economy & benefits','A7':'economy & benefits','A8':'race','A9':'overhyped','A10':'governance'}
def load(path):
    d = pd.read_excel(path, sheet_name='Coding')
    d = d[d['Statement'].astype(str).str.match(r'S\d')].rename(columns=COLS)
    for c in COLS.values(): d[c] = d[c].astype(str).str.strip().replace({'nan':None,'':None})
    d['argument'] = d['argument'].str.split().str[0]
    new = pd.read_excel(path, sheet_name='Coding'); new = new[new['Statement'].astype(str).str.upper()=='NEW']
    return d.set_index('Statement'), new
def alpha(units):
    """units: list of lists of values (None = missing). Nominal Krippendorff's alpha."""
    o = Counter(); 
    for vals in units:
        v = [x for x in vals if x is not None]; m = len(v)
        if m < 2: continue
        for a, b in itertools.permutations(range(m), 2): o[(v[a], v[b])] += 1/(m-1)
    n_c = Counter();
    for (a, b), w in o.items(): n_c[a] += w
    n = sum(n_c.values())
    if n <= 1: return float('nan')
    Do = sum(w for (a, b), w in o.items() if a != b)
    De = sum(n_c[a]*n_c[b] for a in n_c for b in n_c if a != b) / (n-1)
    return 1.0 if De == 0 else 1 - Do/De
names = [p.split('_')[-1].split('.')[0].capitalize() for p in args]
data = [load(p) for p in args]
sheets = [d for d, _ in data]
ids = sheets[0].index
rows = []
print(f"Coders: {', '.join(names)} · statements: {len(ids)}\n")
print(f"{'variable':<20}{'units':>6}{'alpha':>8}   pairwise % agreement")
for var in ['codable','actor_type','stance','argument','argument_group']:
    units = []
    for sid in ids:
        vals = []
        for s in sheets:
            v = s.at[sid,'argument' if var=='argument_group' else var]
            if var != 'codable' and s.at[sid,'codable'] != 'yes': v = None
            if var == 'argument_group' and v is not None: v = GROUP.get(v, v)
            vals.append(v)
        units.append(vals)
    a = alpha(units)
    pw = []
    for i, j in itertools.combinations(range(len(sheets)), 2):
        both = [(u[i], u[j]) for u in units if u[i] is not None and u[j] is not None]
        pw.append(f"{names[i][:2]}–{names[j][:2]} {100*sum(x==y for x,y in both)/max(len(both),1):.0f}%")
    nu = sum(1 for u in units if sum(x is not None for x in u) >= 2)
    flag = '' if a >= 0.67 else '  < 0.67'
    print(f"{var:<20}{nu:>6}{a:>8.2f}   {' · '.join(pw)}{flag}")
for sid in ids:
    vals = {n: tuple(s.loc[sid, ['codable','actor_type','stance','argument']]) for n, s in zip(names, sheets)}
    if len(set(vals.values())) > 1:
        r = {'statement': sid, 'article': sheets[0].at[sid,'Article'], 'actor': sheets[0].at[sid,'Actor'], 'snippet': sheets[0].at[sid,'Snippet']}
        for n, v in vals.items():
            r[n] = ' / '.join(x or '–' for x in v)
            r[f'notes_{n}'] = sheets[names.index(n)].at[sid, 'Notes / doubts'] if 'Notes / doubts' in sheets[0] else None
        rows.append(r)
news = pd.concat([nw.assign(coder=n) for n, (_, nw) in zip(names, data)])
with pd.ExcelWriter(out) as w:
    pd.DataFrame(rows).to_excel(w, 'Disagreements', index=False)
    news.to_excel(w, 'NEW statements', index=False)
print(f"\n{len(rows)} statements with any disagreement, {len(news)} NEW rows → {out}")
