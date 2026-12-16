"""LLM statement extraction with codebook v2 (Team 6, AI pause debate).

Claude reads one article and returns every statement (actor + actor type + stance + argument)
following the rules of docs/codebook_v2.md (sections 2-7 are sent with every request).

Run from pipeline/ on your own computer:

    pip install anthropic pandas openpyxl tqdm
    export ANTHROPIC_API_KEY=sk-ant-...          (Windows: set ANTHROPIC_API_KEY=...)

    python llm_extract.py validate --model haiku --out ../data   # 1. the 80 gold-standard articles
    python validate_extraction.py --model haiku --out ../data    # 2. scores vs. the gold standard
    python llm_extract.py run --model haiku --out ../data        # 3. all relevant articles (only if 2 passes)

Start with haiku (team decision). If step 2 says FAIL, repeat steps 1-2 with --model sonnet,
then opus. Use the model that passes for step 3.

Article texts:
    validate  reads the Articles tab of the pair coding sheets (data/coding/coding_pair*_*.xlsx),
              so it needs no other text file.
    run       reads data/06_relevant_articles.csv plus every file given with --extra
              (e.g. --extra ../data/ipo/06_relevant_articles.csv for the listing window).
              Each file needs the columns id, title, media_name, text.

Cache: data/10_llm_extract_cache_<model>.jsonl. Stop any time (Ctrl+C) and restart; finished
articles are not sent again. Delete the cache file only if you change the prompt.

Outputs (data/):
    10_llm_statements_validate_<model>.csv   statements for the gold articles (contains snippets: team-only)
    10_llm_statements_<model>.csv            statements for all relevant articles (contains snippets: team-only)

Cost estimate before spending anything (no API key needed, nothing is sent):

    python llm_extract.py estimate --out ../data                       # gold articles + all relevant
    python llm_extract.py estimate --out ../data --extra ../data/ipo/<relevant file>.csv
"""
from __future__ import annotations

import argparse
import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
from tqdm import tqdm

MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5"}
MODEL = MODELS["haiku"]
WORKERS = 4
CODEBOOK = Path(__file__).resolve().parent.parent / "docs" / "codebook_v2.md"
SAMPLE = "08_coding_sample.csv"
RELEVANT = "06_relevant_articles.csv"
CACHE = "10_llm_extract_cache_{model}.jsonl"
OUT_VALIDATE = "10_llm_statements_validate_{model}.csv"
OUT_RUN = "10_llm_statements_{model}.csv"

ACTOR_TYPES = ["industry", "academia", "civil society", "government & politics",
               "international org", "media & other"]
STANCES = ["pro", "anti", "neutral"]
ARGUMENTS = [f"A{i}" for i in range(11)]


def codebook_rules() -> str:
    """Sections 2-7 of codebook v2 (unit, variables, actors, stance, arguments, hard cases)."""
    text = CODEBOOK.read_text(encoding="utf-8")
    start = text.index("## 2. Unit of analysis")
    end = text.index("## 8. Coding sheet")
    rules = text[start:end]
    # the reliability-round note about pre-identified statements does not apply to the LLM
    rules = re.sub(r"In the reliability rounds the statements are \*\*pre-identified\*\*.*?\n\n", "",
                   rules, flags=re.S)
    return rules


SYSTEM_HEAD = """You are a trained content-analysis coder in a research project on the 2026 \
news debate about pausing, slowing or banning frontier AI development. You code one \
English-language news article at a time with the project's codebook (v2) below.

Your task: find EVERY statement in the article that meets the codebook's definition of a \
statement, and code each one. Follow the codebook exactly, in particular:
- the unit rules and the minimum content rule (section 2): never output a statement that \
would be neutral + A0; skip unnamed sources, plain facts and the reporter's own framing;
- decide the stance ONCE PER ACTOR PER ARTICLE (section 5.1) and give all of that actor's \
statements that stance;
- one row per actor + argument: if the same actor repeats the same argument, output it once; \
a different argument from the same actor in a separate sentence is a separate statement;
- the decision order for arguments (section 6.1): reason first (A1-A9), else governance \
design (A10), else A0;
- the boundaries and hard cases in sections 6.3 and 7.

For each statement give a short snippet copied word for word from the article (the \
sentence or quote the code rests on, at most about 40 words; use "..." to shorten), the \
actor's full name as first given (or the organisation's short name), the actor's \
affiliation (actor_org, empty for organisations), actor_type, stance and argument code.
If the article contains no codable statement, return an empty list.

=== CODEBOOK v2 (sections 2-7) ===
"""

SCHEMA = {
    "type": "object",
    "properties": {
        "statements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "snippet": {"type": "string"},
                    "actor": {"type": "string"},
                    "actor_org": {"type": "string"},
                    "actor_type": {"type": "string", "enum": ACTOR_TYPES},
                    "stance": {"type": "string", "enum": STANCES},
                    "argument": {"type": "string", "enum": ARGUMENTS},
                },
                "required": ["snippet", "actor", "actor_org", "actor_type", "stance", "argument"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["statements"],
    "additionalProperties": False,
}

_lock = threading.Lock()


def extract(client, system: str, title: str, outlet: str, date: str, text: str) -> dict:
    import anthropic  # noqa: F401  (imported here so --help works without the package)
    params = dict(
        model=MODEL,
        max_tokens=16000,
        system=system,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}},
        messages=[{"role": "user",
                   "content": f"Outlet: {outlet}\nDate: {date}\nTitle: {title}\n\n{text}"}],
    )
    if MODEL != MODELS["haiku"]:
        params.update(betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    response = client.beta.messages.create(**params)
    if response.stop_reason in ("refusal", "max_tokens"):
        return {"statements": None, "error": response.stop_reason}
    raw = "".join(b.text for b in response.content if b.type == "text")
    out = json.loads(raw)
    # drop rows the codebook does not allow (neutral + A0)
    st = [s for s in out["statements"] if not (s["stance"] == "neutral" and s["argument"] == "A0")]
    return {"statements": st, "error": ""}


def load_cache(path: Path) -> dict[str, dict]:
    cache = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                if not rec.get("error"):
                    cache[rec["id"]] = rec
    return cache


def extract_all(arts: pd.DataFrame, out: Path) -> pd.DataFrame:
    """arts needs id, title, media_name, publish_date, text. Returns one row per statement."""
    import anthropic
    system = SYSTEM_HEAD + codebook_rules()
    cache_path = out / CACHE.format(model=MODEL.split("-")[1])
    cache = load_cache(cache_path)
    todo = arts[~arts["id"].isin(cache)]
    print(f"[extract] {len(arts)} articles, {len(arts) - len(todo)} cached, {len(todo)} to send")
    if len(todo):
        client = anthropic.Anthropic(max_retries=6)

        def work(row):
            try:
                rec = extract(client, system, row.title, row.media_name, row.publish_date, row.text)
            except (anthropic.BadRequestError, json.JSONDecodeError, KeyError) as e:
                rec = {"statements": None, "error": f"{type(e).__name__}: {e}"[:300]}
            rec["id"] = row.id
            with _lock, open(cache_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            return rec

        with ThreadPoolExecutor(WORKERS) as pool:
            futures = [pool.submit(work, r) for r in todo.itertuples()]
            for fut in tqdm(as_completed(futures), total=len(futures)):
                rec = fut.result()
                if rec.get("error"):
                    tqdm.write(f"  {rec['id'][:12]}: {rec['error']}")
                else:
                    cache[rec["id"]] = rec
    rows = []
    for i in arts["id"]:
        if i in cache:
            for n, s in enumerate(cache[i]["statements"], 1):
                rows.append({"id": i, "statement_no": n, **s})
    missing = sum(i not in cache for i in arts["id"])
    if missing:
        print(f"  {missing} articles failed. Run the same command again to retry them.")
    return pd.DataFrame(rows, columns=["id", "statement_no", "snippet", "actor", "actor_org",
                                       "actor_type", "stance", "argument"])


PRICES = {"haiku": (0.10, 0.50), "sonnet": (2.00, 10.00), "opus": (4.00, 20.00)}  # $ per 1M tokens, Dec 2026
OUT_TOKENS_PER_ARTICLE = 1500   # JSON statements + reasoning at effort "medium" (generous guess)


def estimate(sets: dict[str, pd.DataFrame]) -> None:
    """Rough cost per model, from text length only (about 3.5 characters per token)."""
    sys_tok = len(SYSTEM_HEAD + codebook_rules()) / 3.5
    print(f"System prompt (codebook rules): ~{sys_tok:,.0f} tokens, sent with every article")
    print(f"Assumed output: ~{OUT_TOKENS_PER_ARTICLE} tokens per article\n")
    print(f"{'articles':<22}{'n':>6}{'input tok':>12}" + "".join(f"{m:>10}" for m in PRICES))
    for name, arts in sets.items():
        n = len(arts)
        inp = n * sys_tok + sum(len(str(t)) + 200 for t in arts["text"]) / 3.5
        outp = n * OUT_TOKENS_PER_ARTICLE
        cost = {m: (inp * a + outp * b) / 1e6 for m, (a, b) in PRICES.items()}
        print(f"{name:<22}{n:>6}{inp:>12,.0f}" + "".join(f"{'$' + format(c, '.2f'):>10}" for c in cost.values()))
    print("\nRough estimate (+/- 30%). The real cost is shown in your Anthropic console under Usage.")
    print("Whether the model PASSES can only be known by running `validate` (the cheap step).")


def gold_articles(out: Path) -> pd.DataFrame:
    """Texts of the 80 double-coded articles, from the Articles tab of the pair sheets."""
    frames = []
    for f in sorted((out / "coding").glob("coding_pair*_*.xlsx")):
        a = pd.read_excel(f, sheet_name="Articles", dtype=str)
        a = a.rename(columns={"No": "article", "Outlet": "media_name", "Date": "publish_date",
                              "Title": "title", "Article ID": "id", "Full text": "text"})
        frames.append(a[["article", "id", "media_name", "publish_date", "title", "text"]])
    if not frames:
        raise SystemExit(f"No coding_pair*_*.xlsx in {out / 'coding'}")
    arts = pd.concat(frames).drop_duplicates("id").fillna("")
    sample = pd.read_csv(out / SAMPLE, dtype=str)
    arts = arts[arts["id"].isin(sample["id"])]
    print(f"[extract] {len(arts)} gold-standard articles (expected 80)")
    return arts


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["validate", "run", "prompt", "estimate"])
    ap.add_argument("--out", type=Path, default=Path("../data"))
    ap.add_argument("--model", choices=list(MODELS), default="haiku")
    ap.add_argument("--extra", type=Path, nargs="*", default=[],
                    help="more article CSVs for run (id, title, media_name, text)")
    args = ap.parse_args()
    global MODEL
    MODEL = MODELS[args.model]
    if args.step == "prompt":   # print the system prompt to check it, no API call
        print(SYSTEM_HEAD + codebook_rules())
        return
    if args.step == "estimate":
        sets = {"validate (gold)": gold_articles(args.out)}
        paths = ([args.out / RELEVANT] if (args.out / RELEVANT).exists() else []) + list(args.extra)
        if paths:
            sets["run (all relevant)"] = pd.concat([pd.read_csv(p, dtype=str) for p in paths]) \
                .drop_duplicates("id").fillna("")
        else:
            print(f"(no {RELEVANT} in {args.out}: only the validate step is estimated)")
        estimate(sets)
        return
    print(f"[extract] model: {MODEL}")
    tag = args.model
    if args.step == "validate":
        arts = gold_articles(args.out)
        res = extract_all(arts, args.out)
        res = res.merge(arts[["id", "article"]], on="id", how="left")
        path = args.out / OUT_VALIDATE.format(model=tag)
    else:
        frames = [pd.read_csv(args.out / RELEVANT, dtype=str)] + \
                 [pd.read_csv(p, dtype=str) for p in args.extra]
        arts = pd.concat(frames).drop_duplicates("id").fillna("")
        if "publish_date" not in arts:
            arts["publish_date"] = ""
        res = extract_all(arts, args.out)
        path = args.out / OUT_RUN.format(model=tag)
    res.to_csv(path, index=False)
    print(f"\n  {len(res)} statements from {res['id'].nunique()} articles -> {path}")
    print("  Contains snippets from article texts: team-only, never commit.")
    if args.step == "validate":
        print(f"  Next: python validate_extraction.py --model {tag} --out {args.out}")


if __name__ == "__main__":
    main()
