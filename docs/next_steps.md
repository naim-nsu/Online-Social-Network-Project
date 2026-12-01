# Team 6: step-by-step to-do list (updated 01.12.2026)

Scope: ±7 days around the six events (5 Jun, 21 Jul, 18 Aug, 3 Sep, 13 Sep, 19 Nov 2026), 1,204 full texts (1,083 + 121 for the IPO window). Paywalled articles excluded.

✅ = done · 🧑 = team · 🤖 = Claude builds it, the team runs it

## Done
- ✅ Query v1 → v3, Media Cloud export, dedupe, link check, download (2,079 full texts), outlet coverage report
- ✅ Status meetings 22.10 and 05.11
- ✅ Event windows confirmed (±7 days, event day = "after")
- ✅ Relevance sample labelled by two coders (kappa 0.58), disagreements resolved, gold = 81/100, rule confirmed
- ✅ LLM provider: Anthropic; `llm_relevance.py` written

## Thu 19.11 – status meeting 3
1. ✅ LLM relevance filter done 18.11 with Sonnet 5.5 (kappa 0.69, recall 0.96; Haiku failed with kappa 0.54): 907 of 1,083 articles relevant → `06_relevant_articles.csv`.
2. ✅ Codebook v1 (`docs/codebook_v1.md`): actor, actor_org, actor type, stance (pro / anti / neutral), argument A1–A10.
3. ✅ 3 Sep / 13 Sep overlap: one September episode with three periods (pre 27 Aug–2 Sep / between 3–12 Sep / post 13–19 Sep); overlap-free test as robustness check (decided 18.11).
4. ✅ Slides for status meeting 3 (relevance check, LLM filter, September design, codebook v1, timeline).

## By 26.11 – pilot week
5. ✅ Pilot (01.12): Naim and Adnan coded the same 10 articles (52 statements) with v1. Actor type kappa 0.81; stance 0.55 and argument 0.33 below target → ✅ codebook v2 (`docs/codebook_v2.md`): stance per actor per article, A0 "no argument", reason-first decision order, sharper A2/A3, A4, A5/A10.
6. 🤖 BERTopic script on paragraphs; 🧑 first run (independent of the coding).
7. 🤖 Daily news CSV in the shared format for the other teams.

## Thu 03.12 – status meeting 4
- ✅ Pilot reconciliation (01.12): all 41 disagreements resolved with the v2 codes → codebook v2 final. Team is now three coders (Naim, Adnan, Abid).
8. 🤖 Reliability set: 10 fresh articles (D01–D10, 64 statements), `data/coding/coding_rel1_<coder>.xlsx`. 🧑 All three code it independently with v2. 🤖 `pipeline/compare_rel.py` → Krippendorff's α (fallback if argument α < 0.67: codebook v2, section 8).
- ✅ Sixth event window (Anthropic Nasdaq listing, 19 Nov): export 12–26 Nov through the pipeline in `data/ipo/` → 218 stories, 121 full texts, **71 relevant** (48 before, 23 after); daily counts extended to 26 Nov.
9. 🤖 ✅ Sample of 80 articles across all six windows (`data/08_coding_sample.csv`) and pair sheets `data/coding/coding_pair{1,2,3}_<coder>.xlsx`. 🧑 Double coding in rotating pairs (pair 1 Naim + Adnan, pair 2 Adnan + Abid, pair 3 Naim + Abid; 26–27 articles each; coders find the statements themselves). 🧑 Resolve disagreements → gold standard (~90 articles).
10. ✅ First BERTopic results: 23 topics labelled, side-marked and mapped to the themes (`07_topic_labels.csv`). Listing-window paragraphs assigned to the same topics with a classifier (`assign_new_topics.py`, 72% agreement with BERTopic in 5-fold CV). No topic maps to **economy** → open point.
11. ✅ Daily theme counts in `news_daily_counts.csv` (`daily_themes.py`): relevant articles per day with ≥1 paragraph in each theme; per-article themes in `07_article_themes.csv`.

## Thu 17.12 – status meeting 5
12. 🤖 LLM statement extraction (Anthropic, JSON schema); 🧑 run on all relevant articles.
13. 🤖 Validation against the gold standard (F1 / accuracy per variable).
14. 🤖 Actor alias table and network build (networkx → Gephi).
15. 🧑🤖 **Joint COIN analysis with the Hacker News and Bluesky teams** (week of 17.12, already being discussed): compare who reacts first to each event (C1a–C1c).

## Christmas break (18.12 – 06.01)
16. 🧑 Write the paper sections that need no results: Introduction, Related work, Hypotheses, Method (incl. query refinement and outlet coverage).

## Thu 07.01 – status meeting 6
17. 🤖 Analysis notebook. 🧑 Show H1–H3 complete (chi-square, themes before vs after events) and first H4 / H5 numbers (divergence, coalitions).

## Thu 28.01.2027 – final presentation (14:00–16:00, online)
18. 🧑 Finish H4 / H5, Gephi figures, 15–20 slides (10–12 min + 3 min Q&A).

## Fri 12.02.2027 – final paper
19. 🧑 Results, Discussion, Weaknesses & future work; code and results attached. Confirm the exact deadline with the instructors (the site says "two weeks after", 12.02 is 15 days).
