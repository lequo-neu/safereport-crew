# SafeReport Crew

**A multi agent copilot that helps an OSHA area office decide, for each severe injury report,
whether to send an inspector or a letter, and helps a plant learn from injuries like its own.**

Final project for IE5374 Applied Generative AI, by **Seven Team-5374**: Quoc Hung Le (Kevin),
Hamad Al Sulaimi, Khoa Tran. Phases 0 to 3 of 4 are built; phase 4 has the Basic checks B1 to
B8 and the prevention plan; 590 tests pass in the full local offline suite (data built, `models`
extra installed); CI runs the ones that need neither.

| If you want to | Go to |
|---|---|
| run it in ten minutes, with no API key and no cost | [Quick start](#quick-start-for-a-ta) |
| see where each of the five course requirements is met | [Requirements map](#how-the-project-meets-the-five-requirements) |
| understand who it is for and what they need | [Users and their needs](#users-and-their-needs) |
| see how the agents work together | [How it works](#how-it-works) |
| check the measured results | [Results](#results) |
| install and run it on a new machine, with the expected output of each step | [docs/TA_RUN_GUIDE.md](docs/TA_RUN_GUIDE.md) |
| read the final report or the slides | [report PDF](docs/report/SafeReport_Crew_Report.pdf), [slides PDF](docs/report/SafeReport_Crew_Presentation.pdf) |
| read the full plan | [docs/PROPOSAL.md](docs/PROPOSAL.md) |
| see who does what next, and how we work | [docs/TEAM_PLAN.md](docs/TEAM_PLAN.md), [CONTRIBUTING.md](CONTRIBUTING.md) |

## The problem in one minute

When a worker in the US is hospitalized, loses a limb or loses an eye at work, the employer
must report it to OSHA, the federal workplace safety agency, within 24 hours. OSHA has
published **105,996** of these reports (January 2015 to November 2025). Each one is a short
story in free text, such as "an employee's hand was pulled into the rollers while clearing a jam".

For every report, an OSHA area office has to choose:

```mermaid
flowchart LR
  R[/Severe injury report/] --> D{Area office decides}
  D -->|serious, or a rule says so| I[On site inspection<br/>an inspector visits]
  D -->|otherwise| L[RRI letter<br/>the employer investigates<br/>and replies in 5 working days]
```

Only 33.5% of reports led to an inspection, because inspector days are scarce. Today staff read
every story, look up the employer's history by hand and search the regulations themselves.
SafeReport Crew does that reading, checking and planning, then hands a proposed list to a
person, who approves or changes it. **Nothing is sent without a person's approval.**

<details>
<summary><b>Words used in this README</b> (click to open)</summary>

| Word | Meaning |
|---|---|
| OSHA | the US Occupational Safety and Health Administration |
| Area office, Area Director | the local OSHA office and the person who signs off on its decisions |
| RRI letter | Rapid Response Investigation: a letter asking the employer to investigate and reply within five working days |
| Category 1 | OSHA's "must inspect" rules: two or more hospitalized, a worker under 18, a similar report from the employer within 12 months, a hazard under an emphasis program, imminent danger |
| Inspector day | one inspector working one day; in our assumptions an inspection takes 1.5 to 3 days by hazard ([config/triage.toml](config/triage.toml)) |
| 29 CFR 1910, eCFR | the general industry safety regulations, read from the official electronic Code of Federal Regulations |
| General Duty Clause | OSH Act Section 5(a)(1), used when no specific rule covers a hazard |
| OIICS | OSHA's codes for what happened (event), what caused it (source) and the injury |
| State Plan states | states that run their own safety program; most of their reports are not in this data |

</details>

## Quick start for a TA

Everything below runs **offline, with no API key and no cost.** The offline backend answers
every model step from fixed rules, so you see the full flow of agents, routing and checks.

```mermaid
flowchart LR
  A[Step 1<br/>Install<br/>a few minutes] --> B[Step 2<br/>Download the OSHA file<br/>in a browser, 16 MB]
  B --> C[Step 3<br/>Build data and indexes<br/>a few minutes]
  C --> D[Step 4<br/>safereport check]
  D --> E[Step 5<br/>safereport ui<br/>open localhost:7860]
```

**1. Install** (Python 3.11 to 3.13)

```bash
python3.12 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -e ".[dev,embeddings]"
```

`embeddings` adds sentence transformers, torch and FAISS. Leave it out for a lighter install;
retrieval then runs on BM25 alone and the results are weaker. Add `models` (the Anthropic, OpenAI
and Google clients) only if you will run `--live`, including the free local Gemma through LM Studio:
`pip install -e ".[dev,embeddings,models]"`.

**2. Download the reports.** OSHA's site blocks scripted downloads, so open
https://www.osha.gov/sites/default/files/January2015toNovember2025.zip in a browser and put the zip
in `data/raw/`, as it is or unzipped; `build-data` reads either. The "Download the full SIR data set"
button on https://www.osha.gov/severe-injury-reports now gives the December 2025 release, which the
build does not read, so every result uses the same data. Details in [data/raw/README.md](data/raw/README.md).

**3. Build the data and indexes** (the eCFR text comes from a public API with no key; the
embedding model downloads once)

```bash
safereport build-data && safereport fetch-ecfr && safereport build-index && safereport train-baseline
```

**4. Check that everything is ready**

```bash
safereport check
```

**5. Open the app**

```bash
safereport ui
```

Then go to http://localhost:7860. A five minute tour:

| Step | Do this | You should see |
|---|---|---|
| 1 | Keep "Triage officer", Texas, 40 inspector days, click **Load week** | 31 reports, 9 Category 1, 20 inspections and 11 RRI letters, with a reason on each row |
| 2 | Click any row | the case inspector: the story with highlighted words, the checks, the employer's history, the letter as it will be sent |
| 3 | Pick "Area Director" at the top, move a row in the decision bar, click **Ask for changes** | "Plan updated with N changed rows" and what changed |
| 4 | Click **Approve**, then **Approve** again | the first click warns that employer matches are still unanswered (a confirmed match can make a report Category 1); the second resumes the run from its saved state and logs the decision |
| 5 | Open **Ask** and try an example | the answer beside a trace of agents, models, reasons, cost and time |
| 6 | Pick "Plant safety manager", open **Trends and prevention**, write a lockout talk with Vietnamese as the extra language, then click **Make the plan** under Prevention plan | a yearly chart, a state map, two Word files (English and Vietnamese), and the controls to fund first within $40,000 |
| 7 | Pick "Admin", simulate an outage of Claude, ask again | the router falls back to another model and says why |

The same crew runs from the command line:

```bash
safereport ask "Plan this week's inspections with 40 inspector days." --answer state=Texas --approve
```

### What costs money

The default is offline: without `--live`, no model is called at all.

| Command | Who answers | Cost |
|---|---|---|
| `safereport ui`, `safereport ask "..."`, `pytest`, every build command | offline rules, no model | **free** |
| `safereport ui --live --mode private`, `safereport ask "..." --live --mode private` | only Gemma 4 E4B in LM Studio on this machine; cloud keys are not loaded | **free** |
| `--live` with `lowest_cost` or `best_quality` (and API keys in `.env`) | Claude, GPT 5 nano, Gemini, Gemma | **paid**; every reply is cached and all paid calls stop at the team's cap of $1.50 |

The first line of every `ask` run says which it is, for example
`Models answering live: gemma_local (local, free)`. For the free local path, start the LM Studio
server with `google/gemma-4-e4b` loaded (default address `http://localhost:1234/v1`, or set
`LM_STUDIO_URL`); if it is not running, the run says so and the offline rules answer. Keys are
read from `.env` (never committed): `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`.

OpenAI shuts GPT 5 nano down on 11 December 2026 (noted in `config/models.toml`). After that a
`--live` run that routes a step to it gets an error from OpenAI, and the router falls back to the
next model in the chain; the offline default is not affected, and the measured results keep the
model ID they were measured with.

## How the project meets the five requirements

The course asks for five things. Each row says where it lives in the code and how to see it.

| Requirement | What we built | Where in the code | See it |
|---|---|---|---|
| **1. Handles open ended queries** | users ask in their own words; the Planner splits a request into sub tasks with dependencies and asks back when a state or a year is missing | `graph.py` (Planner node), `providers.py` | Ask tab; `safereport ask "Plan this week's inspections with 40 inspector days."` asks "Which state should I look at?" |
| **2. Multi agent architecture** | seven agents on LangGraph with distinct roles: reasoning (Planner, Intake, Standards, Analyst), optimization (Optimizer), decision making (Decision critic), generation (Writer) | `graph.py`, `triage.py`, `domain.py`, `writer.py` | the trace under every answer |
| **3. Interactive user interface** | a Gradio app with a view per role: the week's list beside a case inspector, editable rows, approval with resume, charts, maps, CSV and Word downloads | `app.py`, `views.py` | `safereport ui` |
| **4. Three or more LLMs with routing** | Claude Sonnet 5.5, GPT 5 nano, Gemini 3.5 Flash and local Gemma 4 E4B; the router picks by step, accuracy bar, confidence and cost, and falls back across providers | `router.py`, `config/models.toml`, `backends.py` | Admin page: routing mode, simulated outage, model calls log, Pareto chart |
| **5. Scalability and adaptability** | each agent is a node; models, prices and triage weights live in config; DuckDB on Parquet over 105,996 reports; indexes chosen by industry; new months added as files | `data.py`, `retrieval.py`, `config/` | swap a model in `config/models.toml`, no code change |

### Beyond the baseline

```mermaid
mindmap
  root((SafeReport Crew))
    Agents
      Parallel branch per report with Send
      Critic sends work back, at most 2 retries
      Human approval with resume from SQLite
    Decisions
      OSHA Category 1 rules as hard rules
      Integer program for inspector days
      Relaxed model says how many days are missing
    Trust
      Every citation checked against eCFR
      Every number traced to a FactLedger entry
      OSHA domain rules on each standard
    Models
      Escalation on low confidence
      Fallback with a 60 second cool down
      Names hidden from cloud models
      Paid calls cached and capped
    Data
      70,593 employer spellings matched
      Partial years compared month for month
      OIICS code change in 2024 handled
```

## Users and their needs

Four roles, each opening on its own page. The main user is the triage officer; the plant
safety manager is a secondary user.

```mermaid
flowchart LR
  T([Triage officer]) --> W[This week's reports]
  AD([Area Director]) --> W
  AD --> AP[Approve the list]
  M([Plant safety manager]) --> TR[Trends and prevention]
  AN([Admin]) --> AC[AI controls and evaluation]
  T & AD & M & AN --> ASK[Ask, Evidence view, Downloads]
```

| User | Need | What answers it | Status |
|---|---|---|---|
| Triage officer | **N1** each report coded with its severity, in seconds | stage 1 coding with a confidence threshold | built |
| | **N2** the employer's history across all its spellings (Walmart alone has 340) | employer matching and the matches panel | built |
| | **N3** the rule that applies, with the words that support it | Standards agent and Evidence view | built |
| | **N4** OSHA's Category 1 check, with the criterion that triggered it | Category 1 rules | built |
| | **N5** an RRI letter that asks for the facts the story leaves out | missing facts list and the Writer | built |
| | **N6** a whole week at once | two stage batch | built |
| Area Director | **N7** a proposed list with a reason on every row | the Optimizer | built |
| | **N8** change any row or rule and see the new list | editable list, resume from saved state | built |
| | **N9** what one more or one fewer inspector day changes | inspector day chart | built |
| | **N10** a record of each decision and who made it | decision log | built |
| Plant safety manager | **N11** injuries in plants like theirs, and the trend | trends with charts and maps | built |
| | **N12** the rules for those hazards in plain words | plain language summaries | built |
| | **N13** what to fix first within the budget | prevention plan | built (Advance, #41) |
| | **N14** a shift safety talk in English and, if needed, one of Spanish, Chinese, Tagalog, Vietnamese or Arabic | Writer and Word export | built |
| Admin | **N15** control what each model sees and what it costs | AI controls page, cost log | built |

A day for the area office, end to end:

```mermaid
sequenceDiagram
  actor T as Triage officer
  participant C as SafeReport Crew
  actor D as Area Director
  T->>C: Load the Texas week, 40 inspector days
  C->>C: code 31 reports, check the rules, plan the days
  C-->>T: proposed list, one reason per row
  T->>C: open a report, resolve an employer match, add a note
  D->>C: move a row, add "always inspect" for an employer
  C->>C: resume from the Optimizer and recheck
  C-->>D: new list and what changed
  D->>C: Approve
  C-->>D: decision log, CSV, letters as Word files
```

## How it works

```mermaid
flowchart TD
  U([Request in plain words]) --> P[Planner]
  P -. a state or a year is missing .-> Q[/Ask the user/]
  Q -.-> P
  P --> S1[Stage 1 for every report<br/>classifier, rules, employer match, BM25]
  S1 -- unclear, severe or near the cut --> B{{One branch per report}}
  B --> I[Intake] --> St[Standards] --> A[Analyst]
  A --> M[Merge]
  S1 -- clear --> M
  M --> O[Optimizer]
  O --> W[Writer]
  W --> C[Decision critic]
  C -- breaks a plan rule, at most 2 retries --> O
  C -- a citation or a number fails, at most 2 retries --> W
  C --> H[/Area Director approves/]
  H -- ask for changes --> O
  H -- approve --> L[(Decision log and exports)]
```

| Agent | Kind | What it does |
|---|---|---|
| **Planner** | reasoning | reads the request once, splits it into sub tasks and asks for missing details; the graph handles report fan-out |
| **Intake** | reasoning | reads the story: activity, machine, injury, severity, event code with a confidence, and the facts it leaves out |
| **Standards** | reasoning with retrieval | searches the regulations (BM25 plus embeddings) with terms a model writes in the language of the rules, and cites the section, retaining the closest paragraph for human review |
| **Analyst** | reasoning over data | DuckDB queries, similar past injuries, employer history, trends and charts |
| **Optimizer** | optimization | OSHA's Category 1 rules first, then an integer program (PuLP) that spends the inspector days left; when there are too few days, a relaxed model says how many more are needed |
| **Writer** | generation | inspection briefs, RRI letters, safety talks, answers; every number is a placeholder filled from a FactLedger |
| **Decision critic** | decision making | checks every citation against eCFR, the OSHA domain rules, every number and the plan rules, and sends work back |

**Why two stages?** Sending every report of the Texas week through the model branches takes 78
model calls. Stage 1 codes every report without a model in seconds; only the reports that need
it go to the model branches (19 of 31 in the Texas week), which takes 54 calls (measured offline,
B4, rerun on 4 December 2026).

### How the router picks a model

```mermaid
flowchart TD
  S[A step needs a model] --> C{Cheapest model whose accuracy<br/>clears the bar for this step}
  C --> R[Call it]
  R --> OK{Good answer?}
  OK -- yes --> Done([Use it, log tokens, cost and time])
  OK -- low confidence, close standards,<br/>or the critic rejects it --> Up[Move up to a stronger model] --> R
  R -- timeout, rate limit, server error --> F[Next provider in the fallback chain<br/>Claude, Gemini, GPT, local]
  F --> R
  F -. provider failed every retry .-> CD[Skip it for 60 seconds]
```

Three routing modes: **Lowest cost**, **Best quality**, and **Private**, which keeps every step on
the local model (start the app in it with `safereport ui --live --mode private`). In the other two, a redaction step replaces employer names, addresses and
people's names with placeholders before any call to a cloud model.

Accuracy is a prior from `config/models.toml` until it is measured. Once some models have a
measured accuracy for a step (B7 measured the search terms of Claude and GPT 5 nano), only those
compete for that step, and priors decide only the steps nobody measured.

### What keeps the answers safe

* **No citation without the official text.** The critic checks each section against eCFR and
  OSHA domain rules (a jam cleared on a running machine needs 1910.147; 1910.217 only for
  mechanical power presses; 1910.178 only for powered industrial trucks). A domain-rule
  correction does not establish that the replacement citation is correct. Remaining
  applicability questions require human review; see `docs/OPEN_ISSUES.md`.
* **No number without a source.** The Writer puts placeholders, and only numbers the tools
  recorded fill them.
* **No trend on unequal periods.** The data ends in November 2025, so 2025 is compared with the
  same eleven months of earlier years: a plain yearly count shows a 3.6% fall, the fair
  comparison a 4.5% rise.
* **A person decides.** The graph stops for approval, and every decision is logged with its
  reason and approver.
* **A spending cap.** Paid calls are cached and stop at $1.50 in total.

## The app, page by page

The app follows the plain style of OSHA's Severe Injury Dashboard (blue menu, serif headings,
outcome figures, record tables) and uses no official government mark.

| Page | Who | What is on it |
|---|---|---|
| **This week's reports** | Triage officer, Area Director | totals at the top; the list on the left with filters (All, Category 1, Needs review, Inspection, RRI letter) and a CSV of the selection; a case inspector on the right; the decision bar (move rows, flag an imminent danger, notes, an always inspect rule, Ask for changes, Approve); a map of the week beside the top five events; the inspector day chart; the employer matches panel; a closed routing and audit log |
| **Ask** | everyone | chat beside the trace, an inline chart, the brief as a Word file |
| **Evidence view** | everyone | the story with the words the Intake agent used, beside the cited rule, its checks and the employer's history |
| **Trends and prevention** | Plant safety manager | outcome figures, a yearly chart of four outcomes over the same months, a state map that marks State Plan states, the top five events, the safety talk, the prevention plan |
| **AI controls and evaluation** | Admin | routing mode, redaction, a simulated outage per provider, the model table, the evaluation tables, the Pareto chart of cost against accuracy, every model call |
| **Downloads** | everyone | the list as CSV; briefs, letters, summary and talks as Word files |

Sign in is off by default and the role is picked at the top. Set `SAFEREPORT_PASSWORD` to
require it, with the accounts `triage`, `director`, `manager` and `admin`.

**Languages.** The office works in English: OSHA's reports, the regulations and the letters are
in English, and the Evidence view highlights the story by character position, which translation
would break. Only the safety talk, read aloud to a crew, comes in one more language, chosen from
the five most spoken at home after English in the 2025 American Community Survey (table B16001,
as summarized by [Access Multilingual](https://accessmultilingual.com/resources/languages-spoken-in-the-united-states-census-2024)):
Spanish, Chinese, Tagalog, Vietnamese and Arabic. The translations were drafted with an AI
assistant. Hamad reviewed the Arabic as a native speaker (B1) and Khoa reviewed the Vietnamese
(B5); the Spanish, Chinese and Tagalog still need a native speaker's review before a plant uses
them.

## Results

The test set is our **answer key of 60 manufacturing reports** (51 with a standard, 9 under the
General Duty Clause), labelled with a written guide ([docs/LABELING_GUIDE.md](docs/LABELING_GUIDE.md))
and reviewed by all three of us. It is a final test set: no prompt, weight or threshold was tuned
on it, and every rate has a 95% Wilson interval, because one case moves a rate by about 2 points.

**Does a model help find the right regulation?** Share of the 51 cases where the right section
is in the top 3 (strict):

```mermaid
xychart-beta
  title "Right section in the top 3 (51 cases)"
  x-axis ["BM25 only", "BM25 + embeddings", "+ GPT 5 nano terms", "+ Claude terms"]
  y-axis "Percent of cases" 0 --> 100
  bar [29.4, 41.2, 60.8, 70.6]
```

| Top 3, strict | Hits of 51 | Rate (95% interval) | Gained / lost against no model | Exact McNemar p |
|---|---|---|---|---|
| No model (BM25 plus embeddings) | 21 | 41.2% (28.8 to 54.8) | | |
| GPT 5 nano writes the search terms | 31 | 60.8% (47.1 to 73.0) | 13 / 3 | 0.021 |
| Claude Sonnet 5.5 writes the search terms | 36 | 70.6% (57.0 to 81.3) | 16 / 1 | 0.0003 |

* Claude puts the right section first in 26 cases (51.0%), against 12 without a model.
* Claude against GPT 5 nano: 7 gained, 2 lost (p 0.18), so 51 cases do not settle which is better.
* The whole experiment cost $0.14 of the $1.50 cap. Gemini 3.5 Flash returned server errors for
  most calls on 19 November 2026 and was not scored.

**Event coding without a model** (TF IDF and logistic regression, 1,000 held out 2025 reports):
59.6% on the full code, 78.7% on the two digit group, 90.7% on the one digit division. Coding
only when the confidence is at least 0.7 covers 51% of reports, 80% of them right.

**Employer matching:** of 150 hand checked name pairs, the "same" rule held for 100 of 100 and
45 of 50 "possible" pairs were one employer, so possible matches wait for a person.

**Inspection priority against OSHA's own choices** (B2; the 1,000 reports of the 2025 holdout,
303 inspected): ROC AUC 0.633 (95% interval 0.596 to 0.671) for the crew's ranking, against 0.592
(0.559 to 0.625) for severity alone, a difference of 0.041 (0.003 to 0.079). The Category 2
priority alone scores 0.682; putting Category 1 first lowers it, mainly through the employer
history criterion (OSHA inspected 19 of its 94 reports, 20%; see #18). OSHA's choices are past
practice, not proof of the right choice. The result file keeps a fingerprint of the triage values
(`triage_values_sha256`), so a changed weight shows.

**What the two stage batch saves** (B4; the Texas week, 17 to 23 November 2025, offline):
54 model calls against 78 with every report through the model branches, 24 fewer (30.8%).
Estimated cost including system prompts is $0.026042 against $0.032113 (18.9% lower).
Both strategies produce 9 Category 1 reports, 20 inspections and 11 RRI letters.
No inspection decision, Category 1 classification or priority changed between strategies.
Two cited standards differ (20251111409: 1910.269 against 1910.29;
20251111512: 1910.212 against 1910.243).
Rerun on 4 December 2026 at commit `d8b0c76`, after the warehousing and trenching corrections.
Source: `eval/results/batch_savings.json`. Costs are estimates, not provider invoices.

**OSHA's Category 1 rules, checked on 100 hand labelled 2025 reports** (B3; the rules as they
are, no tuning): Category 1 recall 86% (24 of 28; 95% interval 69 to 94), false alarms 5% (3 of
65; 2 to 13), `cannot_tell` 7%. The misses (K009, K055, K059, K083) and false alarms (K031,
K058, K079) all come from the emphasis program criterion (recall 12 of 18). Employer history
comes from the labeling guide's own script over OSHA's file, not by hand, so 10 of the 28 yes
cases agree with the rules by construction. Agreement with a second labeller on 15 cases:
Category 1 12 of 15 (kappa 0.62). Details and limits in
[docs/reviews/hamad.md](docs/reviews/hamad.md#b3-hand-check-of-the-category-1-rules-issue-4).

**The cited standards, read by hand** (B5; the 15 Texas week reports the critic changed or sent
to a person in an offline BM25 run, 20 construction reports the Falls program leaves out, and one
RRI letter): an invalid 1910.217 could stay as the secondary citation, which the critic now
catches too. Four gaps go to Advance: a fall check that ignores the falling object rules of
1910.28(c) (#32), unrelated secondary citations kept after an energy control correction (#33),
the letter's citation and reply date (#34), and the press check reading only the Intake's word
"press" (#35). 4 of the 20 left out reports describe a worker who fell (#29). Details in
[docs/reviews/khoa.md](docs/reviews/khoa.md).

**Falls program for staffing agencies** (Advance, #30). CPL 03-00-025 covers construction work,
not NAICS 23, so a staffing agency (NAICS 5613) is now covered when the narrative names
construction work and a fall from height. The Category 1 row shows the words that matched. On
the 104,996 reports outside the 2025 holdout it adds 20 reports (7 of 447 staffing reports from
2020 on, the slice not read while writing the rule), removes none and changes nothing in any other
industry; OSHA inspected 10 of the 20. Hamad labelled the 20 by hand (#37): on the 7 test
additions 4 are construction work and a fall to a lower level, 1 is not and 2 cannot be told, so
precision is 4 of 7 (57%, 95% Wilson interval 25 to 84) counting the 2 unclear ones as not
confirmed, and 4 of the 5 decided (80%, 38 to 96); on the 13 development additions it is 12 of 13.
All 3 test reports not labelled yes came in through "scaffold"; the rule was not changed after
the labels. Rule, labels, examples and limits in [docs/FALLS_STAFFING.md](docs/FALLS_STAFFING.md).

**Warehousing program at postal facilities** (Advance, #26). CPL 03-00-026 lists NAICS 491110 only
for processing and distribution centers and leaves out post offices and delivery, so the program
now forces Category 1 for 491110 only when the report names a processing or distribution facility;
delivery or a retail counter takes it out, and a report that names neither (or both) only raises
the priority. It forces 41 instead of 1,334 of the 1,548 491110 reports outside the 2025 holdout.
These are development counts: the words were written after reading those reports, and none of the
changes are labelled yet. Rule and directive quotes in `data/reference/emphasis_programs.toml`;
counts in `eval/results/postal_scope.json`.

**Trenching program read from its directive** (Advance, #27). CPL 02-00-161 covers trenching and
excavation in any industry, so the program is now verified: OSHA's event code for a trench or
excavation cave in (632 from 2024, 651 before, read with the OIICS version) or a narrative that
puts a worker in, into or at the edge of a trench or excavation forces Category 1. Source code 611
alone, which covers ditches too, only raises the priority, and trench drains, floor trenches,
excavators and trenchers no longer bring the program in. Outside the 2025 holdout it forces 394
more reports and removes 556, mostly "excavator" (development counts, no labels yet; indoor
trenches at plants are known false positives, documented and not tuned away). In the Texas week
it adds 20251111409, so the week has 9 Category 1 reports instead of 8, with the same 20
inspections and 11 RRI letters. Counts in `eval/results/trenching_scope.json`.

**The critic on wrong citations put in on purpose** (B6; 24 wrong citations seeded into a copy of
the answer key across seven rules, frozen before scoring, offline): all 24 were caught by the rule
expected (95% interval 86 to 100). The seeds were chosen to hit each rule, so this shows the rules
work as written, not how often real mistakes are caught. 4 of the 51 correct citations were
wrongly challenged (7.8%; 3.1 to 18.5), each because the offline Intake read the story wrong; two
ask for an automatic fix and two for a person. Details in `eval/results/seeded_checks.json`.

**Router accuracy measured outside the answer key** (B7; 50 manufacturing reports from the 2025
holdout, none in the key, labelled by Khoa with 15 checked by Hamad, 13 of 15 agreed before
discussion, frozen before any model run; 35 have a specific standard). Right section in the top 3
(strict):

| Search terms by | Hits of 35 | Rate (95% interval) |
|---|---|---|
| No model (BM25 plus embeddings) | 12 | 34.3% (20.8 to 50.8) |
| GPT 5 nano | 17 | 48.6% (33.0 to 64.4) |
| Claude Sonnet 5.5 | 22 | 62.9% (46.3 to 76.8) |

* Claude against no model: 10 gained, 0 lost (p 0.002); against GPT 5 nano: 7 gained, 2 lost
  (p 0.18). Gemini 3.5 Flash returned server errors again and is not measured.
* These two rates replace the models' retrieve priors in the router. No measured model reaches the
  bars (0.80, 0.88, 0.95), which were set on optimistic priors and were not retuned on this slice,
  so the router sends this step to Claude as the most accurate measured model.
* A provisional offline baseline was seen before the labels were frozen; no model answer was.
* B7 cost about $0.12; the team has spent about $0.26 of the $1.50 cap. Labels, terms and results
  in `data/labels/router_slice.csv` and `eval/results/router_slice.json`.

**Router cost and accuracy comparison** (B8, #9; PR #45).

The retrospective replay uses the same 50 reports as B7,
with 35 eligible reference standards and 15 excluded reports.

| Method | Strict Hit@3 | 95% Wilson interval | Historical cost |
|---|---:|---:|---:|
| Offline hybrid | 12/35 (34.3%) | 20.8% to 50.8% | $0.000000 |
| GPT 5 nano | 17/35 (48.6%) | 33.0% to 64.4% | $0.033275 |
| Claude Sonnet 5.5 | 22/35 (62.9%) | 46.3% to 76.8% | $0.061832 |
| Router replay | 22/35 (62.9%) | 46.3% to 76.8% | $0.061832 |

All four configured backends were registered offline.
The production router was exercised with 16 synthetic
signal combinations under each of the lowest-cost and
best-quality modes. All 32 retrieval decisions chose
Claude using measured accuracy rather than priors.

None of the measured retrieval models clears the
configured accuracy bars (0.80, 0.88 and 0.95).
The router therefore matches the best measured model,
Claude, on both retrieval accuracy and historical cost.

Potential savings on other steps, such as coding and
writing, still depend on unmeasured priors. The chart
does not demonstrate an additional retrieval saving
over Claude or end-to-end decision accuracy.

Gemini and Gemma remain unmeasured and are excluded
from the chart. The replay uses the same B7 slice
that supplied its routing measurements, so it is not
an independent test of router generalization.
The synthetic routing signals are not observed
report-level signals.

Source: `eval/results/router_pareto.json`.

Reproduce offline:

```bash
python scripts/eval_router_pareto.py
```

No additional inference calls or API costs were incurred.

**The prevention plan** (Advance, #41): for a plastics plant in Texas with $40,000 a year and one
severe injury a year, the plan funds the lockout program and machine guarding ($37,000), which
prevents an expected $36,951 to $73,902 of injury cost a year at the low and the high end of the
controls' effects. The injury mix comes from 190 reports of plants like it and the costs from OSHA
Safety Pays; the controls' costs and effects are planning assumptions the user changes. Method, a
budget sweep and limits in [docs/PREVENTION_PLAN.md](docs/PREVENTION_PLAN.md).

The B2 and B3 numbers above were measured with the rules at bb68e2b, before #30; a rerun on
`main` now uses the new Falls rule and the warehousing and trenching scopes of #26 and #27, and can
differ, so check out bb68e2b to reproduce them. B4 was
rerun on 4 December 2026 at `d8b0c76` using the updated rules
and hybrid retrieval. The original B2 and B3 results remain unchanged.

All numbers are in [eval/results](eval/results). Reproduce them without any paid call:

```bash
safereport eval-baselines
```

```bash
safereport live-summary
```

```bash
python scripts/score_seeded_checks.py
```

**OSHA changed its event codes in January 2024** (OIICS 2 to OIICS 3; group 64 means "caught in
machinery" before and "struck by a falling object" after). So the coder is trained on OIICS 3
reports, the data layer refuses an event code filter across January 2024, and older reports get
an estimated OIICS 3 code, marked as estimated on every chart.

## Repository map

```text
src/safereport/
  graph.py         the seven agents as a LangGraph graph, interrupts, checkpoints
  router.py        model choice, escalation, fallback, cool down
  providers.py     Anthropic, OpenAI, Google and LM Studio adapters
  offline.py       the offline backend used without keys and in tests
  triage.py        Category 1 rules and the inspector day integer program
  prevention.py    the prevention plan: Safety Pays costs and the budget integer program
  domain.py        OSHA domain checks used by the critic
  retrieval.py     BM25, FAISS and the index registry (Part 1910, Part 1926 when built)
  data.py          DuckDB over Parquet, filters that respect the 2024 code change
  employers.py     employer matching and saved match decisions
  redaction.py     names and addresses hidden from cloud models
  writer.py        templates for briefs, letters, talks and answers
  spend.py         reply cache and the $1.50 cap
  app.py, views.py the Gradio app
config/            models.toml (models, prices, router), triage.toml (weights, days), prevention.toml (controls)
data/labels/       the answer key, the three reviewers' files and the Category 1 hand check
eval/results/      every measured number
docs/              proposal, labelling guide, related products, open issues, AI use, reviews, Falls for staffing (#30), prevention plan (#41)
tests/             590 tests, offline, no keys
```

## For developers

```bash
pytest -q
```

```bash
ruff check . && ruff format --check .
```

| Command | What it does |
|---|---|
| `safereport build-data` | writes `data/processed/reports.parquet` with a `split` column: train (2015 to 2024), holdout (the 1,000 2025 reports in `data/splits/holdout_2025.csv`), recent (other 2025) |
| `safereport fetch-ecfr` | downloads Part 1910 from the eCFR API |
| `safereport build-index` | indexes Part 1910, the General Duty Clause and 12 emphasis programs with BM25 and `BAAI/bge-small-en-v1.5` in FAISS |
| `safereport train-baseline` | trains the event coder and writes an OIICS 3 code for every report |
| `safereport employer-pairs` | scores the hand check of employer matching |
| `safereport eval-live --model claude --smoke 3` | **paid:** format check on reports outside the key |
| `safereport eval-live --model claude --score` | **paid:** one scored run over the key, cached and capped |
| `python scripts/merge_labels.py` | rebuilds `data/labels/answer_key.csv` from the three label files |

Tests that need the built data skip when it is missing, so the suite also runs on a fresh clone,
as in CI (`.github/workflows/ci.yml`: every pull request and push to `main`, Ubuntu, free while the repository is public). Triage weights and inspector days
per inspection are in [config/triage.toml](config/triage.toml).

## Limits

* Most State Plan states are missing from the data, and only reported injuries appear.
* 2025 covers January to November only; trends compare the same months.
* Without a model, the cited standard is the top retrieval result, right for about 41% of the
  key, so offline letters need a person's check.
* OSHA's past inspection choices reflect its own staffing; they are a reference, not proof.
* The reports cannot be linked to the citations OSHA issued (the inspection numbers do not match).
* Inspector days per inspection are assumptions, shown as values you can change.
* The week map plans no travel; one state stands in for one office's territory. Map tiles come
  from CARTO and OpenStreetMap, so the browser needs the internet for them.
* OSHA's Category 1 rules here do not cover repeat offenders and SVEP (the file has no citation
  history) or local and regional emphasis programs, look for employer history only in the same
  state, and leave imminent danger to a person's flag (B3).
* The prevention plan's control costs and effects are assumptions, and its injury mix is that of
  reported severe injuries in plants like the user's, not the plant's own.

More in [docs/OPEN_ISSUES.md](docs/OPEN_ISSUES.md); how we used AI tools is in
[docs/AI_USAGE.md](docs/AI_USAGE.md); related products are compared in
[docs/RELATED_PRODUCTS.md](docs/RELATED_PRODUCTS.md).

## License

MIT, Seven Team-5374. Not an official U.S. government website or product.
