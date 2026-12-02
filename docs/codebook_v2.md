# Codebook v2 – The AI Pause Debate (Team 6)

Version 2, 1 Dec 2026, revised after the pilot. Replaces v1 (`docs/codebook_v1.md`, kept as the record of 19.11). Working copy: the team's shared doc; this file is the snapshot in the repo.

## 0. What changed since v1, and why

Pilot (1 Dec): Naim and Adnan coded the same 10 articles (P01–P10, 52 pre-identified statements) with v1.

| Variable | Agreement | Cohen's kappa | Verdict |
| --- | --- | --- | --- |
| Codable? | 81% | ≈ 0 (prevalence effect: almost all "yes") | rule unclear |
| Actor type | 90% | 0.81 | reliable |
| Stance | 71% | 0.55 | below target |
| Argument | 43% | 0.33 | far below target |

Changes in v2 (each one fixes a pattern of disagreement from the pilot):

1. **Unit (section 2):** every position attributed to a named actor counts. This includes reported positions without a quote, bill co-sponsors, "agreed with X" and sections labelled *Analysis*. New minimum: a statement needs a pause position **or** an argument. Positions the article dates to before our study period are not coded.
2. **Actor type (4.2):** think tanks are civil society even when the author writes an op-ed. Company coalitions are industry. Founders and former staff of tech companies are industry.
3. **Stance (5):** decided **once per actor per article**: the actor's position on a pause anywhere in that article applies to all its statements there. A list of what does and does not count as a pause position.
4. **Argument (6):**
   - new **A0 "No argument given"**;
   - a fixed decision order: reason first, then instrument;
   - sharper boundaries for A2/A3, A4, A5/A10 and A8;
   - A9 also covers "safety talk is self-serving".
5. **Procedure (8):** pilot disagreements reconciled into anchor examples (done 1 Dec, all v2 codes accepted). v2 is tested on the first 10 **fresh** articles of the double coding, coded by all three coders, with a fallback set in advance in case the argument categories still fail.

## 1. Purpose and scope

We code **who says what** about pausing, slowing, banning or regulating AI development: each statement gets an actor, an actor type, a stance and an argument. These codes feed RQ1–RQ2 and the tests of H1 (actor type × stance), H2 (stance × argument), H4 (themes by stance) and H5 (actor coalitions).

- **Corpus:** the articles labelled relevant by the LLM filter (Sonnet 5.5, validated: kappa 0.69, recall 0.96): 907 articles from the ±7-day windows around 5 Jun, 21 Jul, 18 Aug, 3 Sep and 13 Sep 2026. A sixth window around the Anthropic Nasdaq listing (19 Nov, window 12–26 Nov) is added once that export is through the pipeline.
- **Use:** humans code the reliability round and the gold standard; the LLM extraction then applies the same rules to all relevant articles and is validated against the gold standard.

## 2. Unit of analysis: the statement

A statement is **one actor taking a position or giving an argument** on AI risk or on pausing, slowing, banning or regulating AI development.

**Code it when** a position is attributed to an identifiable person or organisation:

- a direct quote ("We need a pause," said X)
- an indirect quote, paraphrase or reported position, with or without a quote ("X is calling for an international organisation to oversee AI")
- a reported action that carries a position: introducing, **co-authoring or co-sponsoring** a bill, signing a letter, supporting a petition, a company pausing or slowing its own development
- agreement with someone else ("Altman and Musk agreed with Amodei"): code the agreeing actor with the same stance as the person they agree with, argument A0 unless they add their own reason
- the author's own view in op-eds, columns, editorials, **and in sections or pieces labelled Analysis, Comment or Opinion**: the actor is the author, typed by the affiliation printed with the piece (an unsigned editorial = "\<outlet\> editorial board", media & other)

**Do not code**

- unnamed groups without an identifiable actor ("critics say", "some experts", "tech insiders")
- facts with no position ("The bill was introduced on 3 Sep")
- the reporter's own framing in unlabelled news text
- dismissive commentary that does not engage with the debate (same rule as the relevance filter)
- positions the article explicitly places **before our study period** ("Altman called the 2023 open letter…"): background, not a 2026 statement

**Minimum content:** a statement must have a pause position (pro or anti) **or** an argument A1–A10. If it would be *neutral + A0*, it is not a statement.
*Pilot example:* Glaese (OpenAI): "We are very far from everything running back to normal" → no position, no argument → not coded.

**Counting rule:** one actor + one stance + one main argument = one statement per article. If the same actor repeats the same point, code it once. If the same actor makes a second, different argument in a separate sentence, that is a second statement.

In the reliability rounds the statements are **pre-identified** in the coding sheet, so both coders code the same units. Coders mark *Codable? = no* for rows that fail the rules above and add statements the sheet missed as NEW rows.

## 3. Variables at a glance

| Variable | Values | Used for |
| --- | --- | --- |
| actor | Normalised name of a person or organisation | RQ1, network |
| actor_org | Affiliation of a person when speaking | Actor type, alias table |
| actor_type | industry / academia / civil society / government & politics / international org / media & other | H1, H5 |
| stance | pro / anti / neutral | H1, H2, H4 |
| argument | A0–A10 (section 6) | H2, H4 |

Agreement (Krippendorff's α ≥ 0.67) is measured on actor_type, stance and argument.

## 4. Actors

### 4.1 Actor and actor_org

- **actor** = the speaker's full name as first given ("Dario Amodei", not "Amodei" or "the CEO"). For organisations, the official short name ("OpenAI", "Future of Life Institute").
- A spokesperson, "a company statement" or an unnamed employee speaking for the organisation → actor = the **organisation**. A named executive stays a person ("Sam Altman", actor_org "OpenAI").
- **actor_org** = the person's affiliation in the role they speak in, as the article states it. Leave empty for organisations.
- Names are merged later in the alias table, so coders do not need to look anything up.

### 4.2 Actor type

Code the type of the role the actor speaks in.

| Actor type | Includes | Examples |
| --- | --- | --- |
| industry | AI labs, tech and other companies, their executives and staff (incl. lab safety researchers), investors, industry associations, **company coalitions**, **founders and former staff** of tech companies | OpenAI, Anthropic, Nvidia, a16z, Open Secure AI Alliance, Bill Gates, Jacob Coxon (ex-Anthropic) |
| academia | Universities and public research institutes, researchers speaking as academics | University of Toronto professor, Mila |
| civil society | NGOs, **think tanks**, advocacy groups, unions, foundations, named activists | Future of Life Institute, PauseAI, Heartland Institute (incl. its op-ed authors) |
| government & politics | Legislators, ministers, heads of state, parties, regulators, agencies, courts | Sen. Bernie Sanders, the White House, UK AI Security Institute |
| international org | Bodies of several states | UN, OECD, G7 |
| media & other | Journalists and columnists, celebrities, religious leaders, members of the public, polls | TechRadar author, a Guardian columnist, a YouGov poll |

**Op-ed authors** are typed by the affiliation printed with the piece, not as media: a think-tank fellow is civil society, a senator is government & politics. Only journalists and columnists of the outlet itself are media & other.

## 5. Stance

Stance answers one question: **is this actor for or against pausing, slowing or banning frontier AI development?**

### 5.1 Stance is decided per actor per article

1. Read the whole article and note, for each actor, whether they take a pause position **anywhere** in it.
2. Give **every** statement of that actor in that article that stance, including statements that on their own only warn about risk or praise AI.
3. An actor with no pause position anywhere in the article is **neutral** in all its statements.
4. Rare case: the same actor is pro in one place and anti in another → code each statement on its own and write "mixed" in the notes.

*Why:* in the pilot, the same actor's statements were split between pro and neutral depending on the sentence. Stance is a position of the actor, so one decision per actor-article is both more reliable and closer to what H1 asks.

### 5.2 What counts as a pause position

| Stance | Counts | Example from the pilot |
| --- | --- | --- |
| pro | Explicit support for a pause, moratorium, slowdown, halt, ban or "pacing" of frontier development, incl. with a condition or a trigger; **a company pausing or slowing its own development** | Anthropic: "the option to slow or temporarily pause" (P01); OpenAI "temporarily slowed the pace of scaling" (P05) |
| anti | Explicit opposition to a pause, slowdown or ban, incl. "regulate instead", "not unless rivals stop too", and **"we must not lose our edge / the race"** said in the pause debate | Talgo: a halt "would be a boon to our adversaries" (P02); Johnson: "some guardrails" but not "lose our edge … with China" (P09) |
| neutral | No pause position: risk warnings, praise of AI, calls for regulation, oversight, audits, transparency or an emergency shut-down mechanism | Papernot on AI hacking (P01); Lieu's AI Kill Switch Act (P09) |

**Not a pause position on their own:**

- **risk warnings**, however strong ("it could kill us all")
- **praise of AI** ("a boom of … economic growth")
- **calls for regulation, scrutiny or an international body**
- a **kill switch** (the ability to shut down a deployed system is not a pause of development)
- **metaphors** ("help me stop the monster")

All of these become pro or anti only through 5.1, when the same actor takes a pause position elsewhere in the article.

**Conditions:** code the direction the actor argues for: "we should pause once X" → pro; "we must not pause unless X" → anti.

## 6. Argument categories

### 6.1 Decision order

Code **one** argument per statement, in this order:

1. **Does the statement give a reason?** A reason says *why*: what is at risk, what is gained, what is lost. Generic words such as "serious risks" or "the dangers of AI" without saying which kind are **not** a reason.
   - Yes → code the reason (A1–A9). If several reasons appear, code the one used to justify the position or demand; if still tied, the first one mentioned.
2. **No reason, but the statement describes how to govern AI** (a treaty, a law, audits, a kill switch, an international effort, open collaboration) → **A10**.
3. **Neither** → **A0**. A0 is only possible with a pro or anti stance (see the minimum content rule in section 2).

*Why:* in the pilot, one coder coded the reason behind a pause call and the other coded the instrument (A10). Reason-first makes A10 the category for governance proposals that carry no justification of their own.

### 6.2 Categories

| # | Category | Definition | Example | Usually used by | BERTopic theme |
| --- | --- | --- | --- | --- | --- |
| A0 | No argument given | Pro or anti position with no reason and no governance design | Altman and Musk "agreed with" Amodei's call (TechRadar, 17 Sep) | – | – |
| A1 | Existential / catastrophic risk | Harm at the scale of humanity or civilisation: extinction, disempowerment, a rival "species" | Suleyman: "a catastrophic threat to human civilization" (TechRadar, 17 Sep) | pause side (pro) | existential risk |
| A2 | Loss of control & security | **What AI does or could do**: escaping control, hacking, deception, rogue behaviour, AI incidents, AI-enabled cyberattacks | Sanders: the companies are "losing control over the technology" (Guardian, 18 Aug) | pause side (pro) | security & hacking |
| A3 | Safety not ready yet | **Where humans lag**: alignment, monitoring, evaluations, safety standards and institutions have not kept up; time is needed. Also claims that safety is now sufficient | OpenAI: "Our standards for monitoring, alignment, and security must stay ahead of those risks" (IBTimes, 19 Aug) | pause side (pro) | existential risk |
| A4 | Current harms & rights | **Harms to people now** from using AI: deepfakes, bias, privacy, children, misinformation. Not AI incidents (A2) | Gould (UK minister): banning deepfake and child-abuse imagery tools (GB News, 14 Sep) | neutral | ethics & rights |
| A5 | Power & accountability | **Who decides, controls or benefits**: companies cannot self-govern, democratic or public control, concentration of power, who should hold the reins | Sanders: "a handful of billionaire Big Tech oligarchs" should not decide the future of humanity (Townhall, 9 Jun) | neutral | ethics & rights |
| A6 | Economy & growth | Economic growth, investment, prosperity, markets, competitiveness of the industry | Talgo: a halt would deliver "a crushing blow to America's economy" (Townhall, 9 Jun) | anti-pause side (anti) | economy |
| A7 | Innovation & benefits | AI brings progress, science, creativity, security benefits; restriction loses them | Delangue: banning open models "would hurt first cyber security defenders, startups" (Daily Caller, 3 Sep) | anti-pause side (anti) | innovation & progress |
| A8 | Race & rivals | Competition with rivals decides the case: China and other states, or less careful labs catching up | Trump: "the only one that is happy about it is China. WHOEVER WINS AI, WINS!" (Independent, 14 Sep) | anti-pause side (anti) | China & geopolitics |
| A9 | Overhyped risks | The risks are exaggerated, hype or fearmongering, **or safety talk serves commercial interests**; a pause could never be enforced | Ball: hard "to separate their safety concerns from their financial interest" (TechCrunch, 28 Jul) | anti-pause side (anti) | existential risk |
| A10 | Governance design | **How to govern**, when no reason is given: treaties, international bodies, licensing, audits, testing, thresholds, kill switches, incident reporting | Gates: an "international organization" to oversee AI (TechRadar, 17 Sep) | neutral | regulation & law |

"Usually used by" is a tendency, not a rule, and it is not a stance code. Always code the stance the actor actually takes. Examples are short excerpts; the full texts are not in this repository.

### 6.3 Boundaries that caused most pilot disagreements

| Pair | Ask | Pilot example → v2 code |
| --- | --- | --- |
| A2 vs A3 | Is the point **what AI does** (A2) or **what humans have not yet built** (A3)? If an incident only opens the sentence and the conclusion is about safety work, code A3 | Altman: pace development "to give ourselves enough time for society to harden" → A3. OpenAI: the incident "points to the need to further strengthen our model's alignment … and monitoring" → A3. Altman: an "extremely sci-fi cyber incident" → A2 |
| A2 vs A4 | AI incidents and hacking → A2. Harm to people from normal use → A4 | Papernot: "anything connected to the internet is now at risk" from AI-powered attacks → A2 |
| A1 vs A2 | Humanity / civilisation scale → A1. Systems, networks, companies → A2 | Coxon: "it could kill us all by the end of the decade" → A1 |
| A5 vs A10 | **Who** decides (A5) or **which instrument** (A10)? | OpenAI: governments, "not private companies acting alone", must set the rules → A5. Obernolte: tiered regulation and audits (FRONTIER Act) → A10 |
| Reason vs A10 | A pause call with a reason gets the reason, not A10 | Sanders: companies "losing control … Pause AI development" → A2. Anthropic/OpenAI petition "to deliberately pace the frontier" (no reason) → A10 |
| A6 vs A7 | Money, growth, prosperity, markets → A6. Progress, science, products, security benefits → A7 | Huang: open models "strengthen safety … accelerate innovation" → A7 |
| A8 | Also covers the race between labs | Anthropic: without coordination a slowdown lets the "least cautious" players catch up → A8 |

## 7. Hard cases

| Case | Rule | Example → code |
| --- | --- | --- |
| Lab leader backs slowing down | Code what they say, even against the H1 expectation | Altman: "no amount of American competitive pressure should justify recklessness" (Houston Chronicle, 14 Sep) → industry, pro, A3 |
| Restraint only if rivals join | Code the direction: a warning against restraint now → anti | Amodei: if "China defects" it could gain "geopolitical dominance" (Guardian, 19 Sep) → industry, anti, A8 |
| Foreign government rejects the warnings | Dismissal that engages with the debate is coded | Guo Jiakun (China MFA): "Fearmongering … will only disrupt … global AI governance" (SFGate, 14 Sep) → government, neutral, A9 |
| President as the only guardrail | Who controls → A5; stance from the article | Trump: the only guardrail AI needs is "a STRONG AND SMART … PRESIDENT" (Independent, 14 Sep) → government, anti (5.1), A5 |
| Unnamed sources | Not coded | "tech insiders told The Post" → skip |
| A speaker reports others' position | Code the speaker's own position; code the named others too if the article reports their position | "all the big US labs and Bernie Sanders got together to call for a treaty" → speaker if he takes a side; the labs only if the article reports their call |
| Agreement with another actor | Same stance as the person agreed with, A0 | Musk "agreed with" Amodei → industry, pro, A0 |
| Lab safety researcher | Always industry | Hubinger (Anthropic): extinction risk "within the next decade" over 10% → industry, neutral (unless pro elsewhere in the article), A1 |
| Report or study with an author organisation | Actor = the publishing organisation | An incident report → actor = the publishing body |
| Same actor, several arguments | One statement per distinct argument in a separate sentence | China, then economic growth → two statements (A8, A6) |
| Past position | Dated before the study period → not coded | Altman on the 2023 open letter → skip |

## 8. Coding sheet and procedure

One row per statement, in one Excel sheet per coder.

| Column | Content |
| --- | --- |
| Article / Statement | P-number and S-number (prefilled in reliability rounds) |
| Snippet | The quote or sentence the code is based on (prefilled) |
| Actor / Actor org | See 4.1 (prefilled) |
| Codable? | yes / no (section 2) |
| Actor type | Dropdown, see 4.2 |
| Stance | Dropdown, see 5 (decide per actor per article first) |
| Argument | Dropdown A0–A10, see 6 |
| Notes | Doubts, hard-case number, "mixed" |

**Procedure** (three coders: Naim, Adnan, Abid)

1. ✅ **Pilot (1 Dec):** Naim and Adnan, 10 articles, codebook v1 → results in section 0.
2. ✅ **Reconciliation (1 Dec):** Naim and Adnan accepted the v2 code for all 41 pilot disagreements (`data/pilot/coding_pilot_reconciliation.xlsx`). These are the anchor examples. Pilot items are **not** used to measure v2 agreement, because both coders have discussed them.
3. **Reliability set (first 10 articles of the double coding):** all three coders code the same 10 **fresh** articles (2 per window, D01–D10, 64 pre-identified statements) independently with v2 (`coding_rel1_<coder>.xlsx`). Krippendorff's α per variable for three coders (`pipeline/compare_rel.py`). Target ≥ 0.67, ideally ≥ 0.80. This replaces a separate second pilot round.
4. **Fallback, fixed now before seeing new data:** if argument α on the reliability set stays below 0.67, the argument is reported at a coarser level with these groups:
   - risk (A1 + A2 + A3)
   - harms & power (A4 + A5)
   - economy & benefits (A6 + A7)
   - race (A8)
   - overhyped (A9)
   - governance (A10)
   - none (A0)

   The fine codes stay in the data. If stance or actor type fail, refine the rule before the pair blocks start.
5. **Double coding in rotating pairs:** 80 further articles (`data/08_coding_sample.csv`), stratified by window and before/after (13 per window, 15 for 13 Sep; articles over 2,500 words left out, 2.8%), in three blocks: pair 1 Naim + Adnan (A01–A27), pair 2 Adnan + Abid (B01–B27), pair 3 Naim + Abid (C01–C26). About 63 articles per person, including the reliability set. Here the coders **find the statements themselves**, so the gold standard also tests which statements the LLM extraction finds; statements are matched across coders by article and actor. Krippendorff's α is reported over all ~90 articles.
6. **Gold standard:** each pair resolves its disagreements (the reliability set by all three); the resolved codes (~90 articles, ~250 statements) validate the LLM extraction (F1 per variable).

For agreement on "Codable?", percent agreement is reported next to α, because almost all pre-identified rows are codable and chance-corrected measures collapse when one value dominates.

Filled coding sheets (`coding_*.xlsx`) contain article snippets; `.gitignore` keeps them out of this public repository.
