# Team 6 analysis plan (v3.2, updated 2026-12-01)

_Who says what, about which themes, and who leads the debate? News media in the AI pause debate, compared with Bluesky and Hacker News (the other two teams)._


**Update v3.2 (01.12): sixth event.** Prof. Hacker asked whether the debate changed before and after the Anthropic IPO. 19 Nov (first trading day; priced 18 Nov) is added as a sixth event with the same ±7-day window (12–26 Nov). It has its own export with query v3 (`data/ipo/`): 218 deduplicated stories, 121 full texts, **71 relevant** with the unchanged validated filter. Pure IPO and stock-market stories count as not relevant; only articles about the pause debate around the listing count. The daily counts of all stories still show how much attention the listing got. Totals now: 1,204 window texts, 978 relevant. The window is outside the 1 Jun–26 Oct analysis window and 27 Oct–11 Nov was not exported, so the daily series has a gap there. Event-window tests for 19 Nov follow the same before/after design (event day = "after").

**Update v3.1 (12–19 Nov):**

- **Text analyses use only the ±7-day windows** around the five events (event day counts as "after"; decided 12.11): 1,083 full texts.
- **Relevance filter done (18.11):** the keyword cutoff kept everything, so relevance is decided by an LLM (Anthropic, Claude Sonnet 5.5), validated on 100 double-coded gold labels (kappa 0.69, recall 0.96). **907 of 1,083 articles are relevant.** Details: `pipeline/relevance_check.md`.
- **3 and 13 Sep form one September episode with three periods** (decided 18.11), see 3.4.
- **Codebook v2** (01.12, after the pilot): `docs/codebook_v2.md` (v1 kept). Stance is pro / anti / neutral, decided per actor per article; one argument per statement (A0–A10). Team is now three coders.
- **Joint COIN question (19.11):** the three teams are already discussing the joint lead/lag analysis and plan to run it together in the week of 17.12 (section 5.2).

**Scope decisions (v3, 3 Nov):**

- **Analysis window: 1 June to 26 October 2026.** That is 3,170 of the 3,496 deduplicated stories (91%). It covers all five key events.
- **Paywalled articles are excluded.** There is no Nexis supplement and no cross-check. The analysis uses only the full texts we could download legally, and the paywall bias is reported as a limitation.
- The joint lead/lag question (C1) stays pending in section 5.2.

**Update v2.1:** the former Reddit team was refused a Reddit research API, and on Prof. Hacker's advice switched to **Bluesky**. Their contact person has agreed to the WhatsApp group and will check the time window, events and keywords.

v2 builds on v1 (kept as `analysis_plan_v1.md`) and focuses on the two points from Prof. Hacker's reply:

- **(A)** the COIN lead/lag question
- **(B)** inductive themes linked to actors and events

Open questions are marked **❓**.

---

## 1. Framing in the COIN seminar

The seminar ("Hidden Signals", Gloor, Hacker and Wolf) studies **Collaborative Innovation Networks**: small, self-organising swarms of insiders who pick up new ideas before the mainstream does. Its toolkit is **honest signals** (rotating leadership, responsiveness, balanced contribution, sentiment, connectors, shared attention), network analysis and the question of whether **the mood or attention of a swarm forecasts what happens later**.

Read through that lens, the three teams map neatly:

| Layer | Platform | Team | COIN role |
|---|---|---|---|
| Insider swarm | Hacker News (developers, researchers) | Hacker News team | "Coolhunters" / early signal |
| Engaged public, plus many journalists, academics and policy people | Bluesky | former Reddit team | Swarm / bridge between insiders and press |
| Mainstream | News media | **Team 6** | Amplifier / agenda-setter |

**The COIN question for our project:** does the insider debate lead the press, or does the press set the agenda that insiders react to? And does this differ by event and by theme?

Bluesky changes the picture a little. Many journalists and researchers post there, so it may act as a **bridge**: reacting quickly to insiders and sharing press articles. That gives a testable chain, Hacker News → Bluesky → press, or the reverse.

This gives the paper a clear "Related work" anchor: Gloor's coolhunting and swarm creativity, agenda-setting theory, and intermedia agenda-setting between social media and news.

---

## 2. Research questions and hypotheses (revised)

| | Statement | Main test |
|---|---|---|
| **RQ1** | Who are the central voices in the news debate? | Actor network centrality |
| **RQ2** | Which positions and arguments do they use? | Statement coding: actor, stance, argument |
| **RQ3** | Which themes structure the debate, and how are they tied to actors and events? | BERTopic on paragraphs |
| **H1** | Industry actors oppose a pause more often than academia, civil society or government | Chi-square, actor type × stance |
| **H2** | The pro-pause side argues with risk/safety; the anti-pause side argues with economics/innovation and geopolitics (China) | Chi-square, stance × argument |
| **H3** | Key events shift the news debate toward new themes (e.g. security after Hugging Face, governance after the Ban ASI Act) | Theme shares before vs after each event |
| **H4** | Pro- and anti-pause actors emphasise different themes, i.e. they talk past each other | Jensen-Shannon divergence plus permutation test |
| **H5 (exploratory)** | Coalitions form across actor types (e.g. industry and civil society on the pro-pause side) | Community detection in the actor network |

The old H3 ("coverage rises after events") is no longer a hypothesis. It stays as a descriptive figure. The COIN lead/lag question (RQ4, C1a to C1c) depends on the other two teams' data, so it is listed under **open questions (section 5.2)** for now.


---

## 3. Our core analysis: themes linked to actors and events (RQ3, H3, H4, H5)

### 3.1 Corpus preparation

- **Restrict to the ±7-day event windows** (5 Jun, 21 Jul, 18 Aug, 3 Sep, 13 Sep): 1,083 full texts.
- **Relevance filter:** 100 articles double-coded (Cohen's kappa 0.58, disagreements resolved, gold = 81/100 relevant). A keyword cutoff did not work (best F1 at "keep all"), so an LLM labels relevance with the agreed rule; accepted at kappa ≥ 0.6 and recall ≥ 0.9 on the gold labels. Result: Claude Sonnet 5.5, kappa 0.69, recall 0.96 → **907 relevant articles**.
- Text-level near-duplicate removal, for reprints with different titles.

### 3.2 Statements: who says what (RQ1, RQ2)

- **Codebook v2** (`docs/codebook_v2.md`, revised after the pilot on 01.12; v1 kept). The unit is one statement (one actor + one stance + one argument per article). Variables:
  - actor, actor_org
  - actor type: industry / academia / civil society / government & politics / international organisation / media & other
  - stance: pro / anti / neutral, decided once per actor per article (a pause supported under a condition counts as pro; "not unless rivals stop too" counts as anti)
  - argument: A0 (no argument) or one of ten categories (A1–A10), each mapped to a BERTopic theme; reason first, governance design (A10) only when no reason is given
- **Pilot (01.12).** Two coders, 10 articles, 52 statements with v1: actor type kappa 0.81, stance 0.55, argument 0.33 → v2. Disagreements reconciled into anchor examples.
- **Gold standard.** About 90 articles: a reliability set of 10 coded by all three coders, then ~80 double-coded in rotating pairs (codebook v2, section 8). Target Krippendorff's α ≥ 0.67 per variable, ideally ≥ 0.80.
- **Automated extraction** on the remaining relevant articles:
  - LLM-assisted extraction to JSON with the Anthropic API (Claude Haiku / Sonnet 5.5), validated against the gold standard with F1 and accuracy per variable.
  - Fallback without an LLM: spaCy NER and quote rules for the actor, plus a small classifier for stance. (Not needed: the team confirmed LLM API access on 2026-11-03.)
- Normalise actor names with an alias table.

### 3.3 Themes with BERTopic (RQ3)

- Unit: **paragraph**, so each statement inherits the theme of its paragraph.
- Use sentence-transformer embeddings with default settings. Reduce to about 15 to 30 topics and label them by hand.
- Map the topics to a short theme list (security, risk, economy, China/geopolitics, regulation, innovation, ethics). The same list can later be shared with the other teams for the lead/lag part.
- Use `topics_over_time` with event lines. This gives the main figure for H3.

### 3.4 Tests

- **H3 (events shift themes):** compare theme shares in the 7 days before and the 7 days after each event (event day counts as "after"; decided 12.11.2026), with a chi-square test or a proportion test per theme. Add one interrupted time-series model per event as a robustness check.
  - **3 Sep and 13 Sep are treated as one September episode with three periods** (team decision, 18.11.2026), because their ±7-day windows overlap on 6–10 Sep (87 articles, 81 relevant): **pre** = 27 Aug–2 Sep, **between** = 3–12 Sep, **post** = 13–19 Sep. Each article belongs to exactly one period, so nothing is counted twice. 3 Sep is tested as pre vs between, 13 Sep as between vs post. The between period is 10 days, so we compare theme **shares**, not counts.
  - Robustness check: repeat the 3 Sep and 13 Sep tests with the overlap days 6–10 Sep left out (pre 27 Aug–2 Sep vs 3–5 Sep; 11–12 Sep vs 13–19 Sep). If the direction of the results holds, report it as confirmation.
  - 5 Jun and 21 Jul have very thin "before" sides after the relevance filter (3 and 8 relevant articles), so their before/after tests are reported descriptively only. The full tests rely on 18 Aug, 3 Sep and 13 Sep. 18 Aug does not overlap with the 21 Jul window.
- **H4 (talking past each other):** compare the theme distribution of pro-pause and anti-pause statements with Jensen-Shannon divergence, against a permutation baseline of 1,000 shuffles of the stance labels. Add a figure of theme shares by stance.
- **H5 (coalitions):** build an actor network in which two actors are linked when they share stance and argument or theme. Run Louvain community detection and report the share of communities that mix actor types. Show an actor–theme two-mode network for the paper figure.
- **RQ1:** degree and betweenness centrality in the actor network, plus the top actors per stance.
- **H1, H2:** chi-square with Cramér's V. Robustness check: excluding the largest outlet (The Guardian) to make sure one outlet does not drive the result.

---

## 4. Timeline, aligned to the seminar dates

| Status meeting | Goal by then |
|---|---|
| **Thu 05.11** | Present the query log, key events, coverage table and this plan. Agree on the shared format with the other teams |
| **Thu 19.11** | Relevance filter done and validated (907 relevant). Codebook v1 |
| **26.11–01.12 (team, no meeting)** | ✅ Codebook pilot on 10 articles → v2. First BERTopic run. Daily news CSV for the other teams |
| **Thu 03.12** | Pilot results and codebook v2; reliability set (10 articles, three coders) under way. BERTopic topics labelled. Export for the sixth event window (Anthropic listing) |
| **By 17.12** | Double coding in rotating pairs and α done, gold standard |
| **Thu 17.12** | Automated extraction validated. Joint COIN lead/lag analysis with the other two teams |
| **Christmas break** | Write Introduction, Related work, Hypotheses, Method |
| **Thu 07.01** | H1–H3 results, first H4 / H5 numbers |
| **Thu 28.01.2027** | Final presentation (15 to 20 slides, 10 to 12 min) |
| **Fri 12.02.2027** | Paper (10 to 20 pages plus code); exact deadline to confirm with the instructors |

**Paper structure required by the seminar:** Introduction, Related work, Hypotheses, Method, Results, Discussion, Weaknesses & future work.

---

## 5. Open questions **❓**

### 5.1 Practical

1. ~~Do we have LLM API access with a small budget?~~ Resolved 2026-11-03: yes, so 3.2 uses LLM-assisted extraction. Provider: Anthropic (decided 17.11).
2. Have the other teams agreed to the shared CSV format and the dictionaries?
3. Can Bluesky (search API, `since`/`until`) and Hacker News (Algolia API) cover 1 Jun to 26 Oct with timestamps and URLs?
4. **Overlap:** Project C originally covered Hacker News *and* Bluesky. Do both other teams now work on Bluesky? If so, they should agree on who does what: for example the Hacker News team keeps sentiment on HN, and the new Bluesky team does tribes and networks on Bluesky. Otherwise one platform would be analysed twice and the comparison would have only two sources.

### 5.2 Joint COIN question with the Bluesky and Hacker News teams (planned for the week of 17.12)

The three teams are already discussing this part and plan to run it together in the week of 17.12. Our input is the daily count of relevant news articles (from 26.11) and, once topics are labelled (03.12), daily theme shares in the shared CSV format.

| | Statement | Main test |
|---|---|---|
| **RQ4 (COIN)** | Do insider communities lead or follow press coverage of the same events? | Event study plus time-series lead/lag |
| **C1a (COIN, attention)** | For technical events (Hugging Face incident, OpenAI training pause), attention on Hacker News peaks **before** the press, with Bluesky in between. For political events (Ban ASI Act, CEO slowdown call), the press leads and Bluesky and Hacker News follow | Onset/peak comparison per event, plus cross-correlation |
| **C1b (COIN, themes)** | New themes (e.g. security after the Hugging Face incident) appear in insider discussion before they become dominant in the press | Lead/lag on theme-level daily series |
| **C1c (COIN, link sharing)** | Most Hacker News and Bluesky posts that link to news articles about an event appear **after** those articles are published, so the platforms amplify the press. The exception is the first hours of technical events | Match shared URLs to our corpus |

Open decisions:

- Should C1a keep the split between technical and political events, or use one direction for all events?
- Do the other teams agree to the shared format below?

#### Draft design (for discussion with the other teams)

##### a) What must be shared between the three teams

Agree on this in the WhatsApp group (contact persons: Adnan and the Bluesky team's contact; the Hacker News team's contact is still open). It is the only part that depends on other teams.

1. **Time window:** 1 Jun to 26 Oct 2026, or the common overlap if a team's data is shorter.
2. **Time unit:** calendar day in **UTC**. News dates from Media Cloud are only day-level, so we can't go finer.
3. **Key events:**
   - 5 Jun: Anthropic's pause mechanism
   - 21 Jul: Hugging Face incident
   - 18 Aug: OpenAI training pause
   - 3 Sep: Ban ASI Act
   - 13 Sep: CEO "Pacing the Frontier" slowdown call. For this one, the exact first day needs checking.
4. **A shared relevance dictionary**, so "about the pause debate" means the same on every platform. Start from our query v3 terms.
5. **A shared theme dictionary** with 6 to 8 themes and a short keyword list each:
   - security & hacking
   - existential / catastrophic risk
   - economy & jobs
   - China & geopolitics
   - regulation & law
   - innovation & progress
   - ethics & rights

   Each team tags its own posts or articles with it. This makes C1b possible without merging corpora.
6. **One CSV per team** in the same format:

```
date, platform, n_total, n_relevant, share_relevant,
n_theme_security, n_theme_risk, n_theme_economy, n_theme_china,
n_theme_regulation, n_theme_innovation, n_theme_ethics,
mean_sentiment (optional)
```

In addition, one file of shared links per platform:

```
post_id, created_at_utc, platform, url
```

##### b) Methods

1. **Event study.** This is the main analysis because it is easy to read and robust. For each event and platform, in a window from −7 to +21 days, measure:
   - **onset**: the first day above baseline + 2 SD, where the baseline is the 28 days before the window
   - **peak day**
   - **half-life**: the days until attention falls back to 50% of the peak

   Then compare onset and peak across platforms. Plot all three series per event, normalised to 1 at the peak.
2. **Cross-correlation** of the normalised daily series. Use the share, not the raw count, and first-difference it to remove the trend. Use lags from −7 to +7 days, both for the full period and per event window. A peak at a negative lag means the insider platform leads.
3. **Granger causality**, both directions (news → HN, HN → news, news ↔ Bluesky, HN ↔ Bluesky). Use a VAR on stationary series with the lag order chosen by AIC (at most 7). Report it as supporting evidence only, because daily data and 300 days give limited power.
4. **C1b (themes):** repeat steps 1 and 2 on the theme series, for example "security" share on HN vs in the news after 21 Jul.
5. **C1c (link sharing).** This is the most direct evidence. Hacker News stories are mostly links, and Bluesky posts often contain links. The other teams send us the URLs and timestamps from their posts. We normalise the URLs with the same function `pipeline.py` uses and match them to our 3,496 stories. For each match we get the time between press publication and the platform post, and we see which outlets insiders share most. Posts linking to *non-news* sources (blogs, arXiv, GitHub, company posts) that appear before any press article show where insiders get ahead of the press.

**Robustness checks:**

- raw counts vs shares
- with and without the biggest spike (14 Sep)
- news counted from all 3,170 stories in the window (metadata), not only the full texts. The paywall bias then doesn't affect the attention series.

##### c) What we deliver to the other teams

Our daily CSV in the agreed format, the event list, and the shared dictionaries. I can add a step to `pipeline.py` that writes this CSV.

---

