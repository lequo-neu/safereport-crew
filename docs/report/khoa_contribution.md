# Model Routing, Evaluation and Reliability

**Contributor:** Khoa Tran (@trankhoa0210)
**Project:** SafeReport Crew, Seven Team-5374
**Related issues:** #6, #7, #8, #9, #11, #19, #38, #49, #53

## Model selection and routing

My main responsibility was improving the reliability
of the Standards agent and evaluating how SafeReport
selects language models.

Instead of assuming that the most expensive model
would always be the best choice, I investigated the
relationship between retrieval accuracy, task
difficulty and inference cost.

Our router supports Claude Sonnet 5.5, GPT-5 nano,
Gemini Flash and local Gemma 4 E4B. It distinguishes
coding, retrieval, decision-making and writing,
with configured accuracy thresholds of 80%, 88%
and 95% for increasing difficulty.

Routing considers Intake confidence, classifier
disagreement, retrieval margin and critic rejection.
The system also supports lowest-cost, best-quality
and private modes, with cross-provider fallback.

In lowest-cost mode, the router selects the cheapest
available model that meets the difficulty-specific
accuracy threshold. If none qualifies, it selects
the strongest available candidate. Best-quality
mode prioritizes accuracy, while private mode
restricts processing to the local model.

Following the B7 review, measured retrieval accuracy
takes precedence over unmeasured priors. Other task
types still rely on configured assumptions.

With all four backends available, the lowest-cost
mode makes the following initial selections:

| Step (agent) | Simple | Moderate / hard | Accuracy basis |
|---|---|---|---|
| Code (Intake) | GPT-5 nano | Claude | Priors |
| Retrieve (Standards) | Claude | Claude | Measured |
| Decide (Planner) | Claude | Claude | Priors |
| Write (Writer) | GPT-5 nano | Claude | Priors |

GPT-5 nano clears the simple-case threshold using
its coding and writing priors of 0.82 and 0.80.
For retrieval, neither measured model clears even
the lowest threshold, so Claude is selected based
on its higher measured accuracy.

The configured input and output prices per million
tokens are $2.00 and $10.00 for Claude, compared
with $0.05 and $0.40 for GPT-5 nano. Gemini has no
confirmed price and is not an initial selection
under this configuration. It remains available
through the fallback chain.

Best-quality mode initially selects Claude for
all four steps. Private mode restricts processing
to local Gemma, which has no API charge but still
requires computing resources. Gemma is also
available in the non-private fallback chain.

These selections describe the current router
behavior, not measured superiority across all
task types. The B4 selective-processing run logged
26 Claude calls and 28 GPT-5 nano calls, with no
Gemini calls, using offline backends.

## B6, citation reliability

I evaluated the Decision Critic using 24 deliberately
seeded citation errors and 51 reference cases.

| Metric | Result | 95% Wilson CI |
|---|---:|---:|
| Expected errors detected | 24/24 (100%) | 86.2 to 100% |
| Reference citations wrongly challenged | 4/51 (7.8%) | 3.1 to 18.5% |

The most useful finding was not simply the detection
rate. Investigating the four false challenges showed
that incorrect upstream Intake facts could cause
the critic to question an otherwise valid citation.

This changed my understanding of reliability:
checking whether a regulation exists is different
from establishing whether it applies to an injury.

B6 measures targeted error detection and correction
eligibility, not successful end-to-end correction
or population-wide accuracy.

## B7 and B8, retrieval accuracy and cost

I constructed a separate 50-report evaluation slice
from the 2025 holdout, outside the original answer
key. Of these, 35 reports had eligible reference
standards. The other 15 were excluded from this
retrieval metric rather than counted as failures.

The reference labels were AI-assisted and reviewed.
A provisional offline baseline was examined before
the final label freeze, so adjudication was not
fully blind. The evaluation slice does not overlap
the original answer key, but it is not an
independently annotated external benchmark.

Strict Hit@3 measures whether the reference primary
OSHA section appears in the first three retrieved
sections.

| Method | Hits | Hit@3 | 95% Wilson CI | Cost (USD) |
|---|---:|---:|---:|---:|
| Offline hybrid | 12/35 | 34.3% | 20.8 to 50.8% | 0 |
| GPT-5 nano | 17/35 | 48.6% | 33.0 to 64.4% | 0.033275 |
| Claude Sonnet 5.5 | 22/35 | 62.9% | 46.3 to 76.8% | 0.061832 |
| Router replay | 22/35 | 62.9% | 46.3 to 76.8% | 0.061832 |

Claude improved retrieval by 28.6 percentage points
over the offline baseline (exact McNemar p = 0.00195).
However, its improvement over GPT-5 nano was not
statistically significant at the 5% level
(p = 0.17969). GPT-5 nano's improvement over the
offline baseline was also not significant at 5%
(p = 0.0625). These are paired comparisons without
multiplicity adjustment.

Gemini returned provider errors before completing
the evaluation. I preserved the incomplete results
rather than assigning an unsupported accuracy score.
Local Gemma also remained unmeasured.

For B8, I evaluated 16 synthetic uncertainty
combinations in each of two routing modes.
All 32 retrieval decisions selected Claude.

Neither measured model reached the configured
retrieval accuracy thresholds. Claude was selected
because it had the strongest measured performance
among the available measured candidates.

The router matched Claude's measured retrieval
performance and historical cost. The replay required
no additional paid inference, but it did not
demonstrate retrieval savings over Claude.

The B8 evaluation reused B7 measurements rather than
an independent test set. Potential savings from
routing simple coding and writing tasks to cheaper
models remain based on priors.

## B4, updated processing efficiency

During release preparation, I reran the B4 evaluation
after the updated OSHA emphasis-program rules.

Using hybrid retrieval, selective processing sent
19 of 31 reports through stage 2 and recorded 54
model calls compared with 78 under full processing.

This represents 30.8% fewer recorded calls and
18.9% estimated inference cost savings.

Both strategies produced nine Category 1 reports,
20 inspections and 11 RRI letters. Inspection
decisions, Category 1 classifications and priorities
remained unchanged, although two cited standards
differed.

Estimated cost including system prompts decreased
from $0.032113 to $0.026042. These figures are
estimates based on offline token counts and
configured prices, not provider invoices.
This is a single-week comparison, not a
population-level estimate.

## Iteration and limitations

Peer review influenced several decisions in my work.
The B5 review raised citation relevance concerns.
B6 identified errors originating from Intake.
The B7 review led to measured-first routing, while
B8 feedback clarified the limits of retrospective
cost-accuracy comparisons.

I also addressed Windows line-ending differences
that affected frozen evaluation files (#50), added
the routing and evaluation notebook sections (#52),
and prepared the v1.0.0 release with an offline
Gradio demonstration (#54). The release candidate
passed 581 regression tests and executed all 40
notebook code cells without errors. Kevin independently
confirmed the regression results and Gradio startup.
PR #54 was approved and merged, and v1.0.0 was tagged.
Fresh validation in Colab remains a separate team task.

One unresolved edge case is documented in #53:
the narrative "An employee was injured." can
produce an existing but irrelevant OSHA citation
without the critic requesting clarification.

Kevin's release review also identified a regulatory
coverage limitation in report 20251111409, a trench
cave-in. Selective processing cited 1910.269, while
full processing cited 1910.29. Neither is a trenching
standard. The current index covers Part 1910 but not
the excavation requirements in Part 1926 Subpart P.
Identical inspection decisions therefore do not
establish equivalent citation quality.

These findings reinforce the need for human review.
SafeReport is a decision-support prototype, not
an autonomous regulatory enforcement system.

## AI use

I used ChatGPT to support implementation, debugging,
evaluation design, documentation and report drafting.
I checked the generated suggestions against the
repository, saved evaluation results, regression
tests and feedback from my teammates.

Kevin used Grok (xAI) to draft the original answer
key and verified it against the labeling guide
before team review. Grok is not one of the four
routed models.

## Evidence and reproducibility

The following references identify the preserved
evaluation artifacts. The exact execution revisions
for B6 to B8 were not captured in the available
result metadata. Recording commits identify where
the artifacts were saved on the PR branches.
The corresponding merged commits provide
reproducible references on main.

| Evaluation | Result file in eval/results/ | Recording commit | Merged commit |
|---|---|---|---|
| B6 | seeded_checks.json | 3270fa8 | 8f052e4 (#44) |
| B7 | router_slice.json | a75b866 | 5568561 (#42) |
| B8 | router_pareto.json | d004bda | 69999b4 (#45) |
| B4 | batch_savings.json | d71f147 | e2eaed1 (#54) |

I executed the updated B4 evaluation at d8b0c76
on 4 December 2026. Kevin independently reproduced
the same results at that revision. The result was
recorded at d71f147, merged as e2eaed1 in PR #54
and released as v1.0.0.

I subsequently reran B4 on the report branch using
code and configuration identical to v1.0.0, with
the existing local data and indexes. Every JSON
value matched the frozen release artifact.
No paid inference was used.

Model selection settings are documented in
config/models.toml. Additional methodology,
limitations and AI disclosures are available in
README.md, docs/OPEN_ISSUES.md and docs/AI_USAGE.md.

This contribution is intended for integration into
the team's final report of 3 to 5 pages under Issue #11.

## Direct evidence links

- [B5 standards review](https://github.com/lequo-neu/safereport-crew/pull/31)
- [B6 citation evaluation](https://github.com/lequo-neu/safereport-crew/pull/44)
- [B7 measured routing](https://github.com/lequo-neu/safereport-crew/pull/42)
- [B8 cost-accuracy comparison](https://github.com/lequo-neu/safereport-crew/pull/45)
- [Cross-platform evidence integrity](https://github.com/lequo-neu/safereport-crew/pull/50)
- [Notebook evaluation and edge cases](https://github.com/lequo-neu/safereport-crew/pull/52)
- [Short-narrative limitation](https://github.com/lequo-neu/safereport-crew/issues/53)
- [Release preparation and B4 rerun](https://github.com/lequo-neu/safereport-crew/pull/54)

The individual contribution is a reviewable source
draft. Its contents will be condensed during the
integration of the final five-page team report.
