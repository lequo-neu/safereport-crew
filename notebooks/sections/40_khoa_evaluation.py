# Owner: Khoa (issue #38). Evaluation evidence, visualizations and interpretation.

# %% [markdown]
# ## 18. The evaluation numbers (Khoa)
#
# The previous sections demonstrate how the agents work together.
# This section asks how well individual components performed in
# the team's saved evaluations.
#
# We keep the original answer-key benchmark, the B4 batch
# experiment, the B6 citation stress test and the B7/B8 routing
# evaluations separate. Their samples and objectives differ.
#
# Every reported metric is loaded from the pinned repository,
# not copied into the notebook as a fixed result.

# %%
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def read_result18(filename):
    path = REPO_DIR / "eval" / "results" / filename
    return json.loads(path.read_text())


baseline18 = read_result18("phase1_baselines.json")
live18 = read_result18("live_terms_summary.json")
batch18 = read_result18("batch_savings.json")
seeded18 = read_result18("seeded_checks.json")
slice18 = read_result18("router_slice.json")
pareto18 = read_result18("router_pareto.json")

display(
    pd.DataFrame(
        [
            ("Event coder and retrieval baseline", "phase1_baselines.json"),
            ("Original model-term benchmark", "live_terms_summary.json"),
            ("B4: two-stage processing", "batch_savings.json"),
            ("B6: citation checks", "seeded_checks.json"),
            ("B7: retrieval measurements", "router_slice.json"),
            ("B8: router replay", "router_pareto.json"),
        ],
        columns=["Evaluation", "Source file"],
    )
)

print("Evaluation evidence from pinned commit:", COMMIT)

# %% [markdown]
# ### 18.1 Event coding: accuracy and confidence
#
# The stage 1 classifier predicts an OSHA event code.
# Accuracy is reported at three levels of detail.
#
# The confidence curve shows a practical trade-off:
# accepting fewer automatic classifications can improve
# the accuracy of the accepted predictions.

# %%
event18 = baseline18["event_baseline"]

event_rows18 = []

for level, rate in event18["accuracy"].items():
    low, high = event18["accuracy_ci95"][level]

    event_rows18.append(
        {
            "Code level": level,
            "Accuracy": f"{rate:.1%}",
            "95% interval": f"{low:.1%} to {high:.1%}",
            "Holdout reports": event18["holdout_reports"],
        }
    )

display(pd.DataFrame(event_rows18))

coverage18 = pd.DataFrame(event18["coverage_curve"])

fig, ax = plt.subplots(figsize=(7.5, 4.2))

ax.plot(
    coverage18["threshold"],
    coverage18["accuracy"],
    marker="o",
    label="Accuracy among accepted predictions",
)

ax.plot(
    coverage18["threshold"],
    coverage18["coverage"],
    marker="s",
    linestyle="--",
    label="Share accepted automatically",
)

ax.set(
    xlabel="Minimum confidence",
    ylabel="Accuracy / coverage",
    title="Stage 1 classification: accuracy versus coverage",
    ylim=(0, 1.05),
)

ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.grid(alpha=0.2)
ax.legend(loc="best")
fig.tight_layout()
plt.show()
plt.close(fig)

# %% [markdown]
# ### 18.2 Original benchmark: standards retrieval
#
# Strict Hit@3 asks whether the reference standard appears
# among the first three retrieved results.
#
# This is the original answer-key benchmark. It is not the
# B7 slice used to populate measured routing accuracy.

# %%
hybrid18 = baseline18["retrieval"]["hybrid_narrative_and_codes"]

original_rows18 = [
    {
        "Method": "Offline hybrid",
        "Cases": hybrid18["cases"],
        "Accuracy": hybrid18["strict_at_3"],
        "Lower": hybrid18["strict_at_3_ci95"][0],
        "Upper": hybrid18["strict_at_3_ci95"][1],
    }
]

for name in ("gpt_nano", "claude"):
    model = live18["models"][name]
    metric = model["strict_at_3"]

    original_rows18.append(
        {
            "Method": settings17.model(name).label,
            "Cases": model["cases"],
            "Accuracy": metric["rate"],
            "Lower": metric["ci95"][0],
            "Upper": metric["ci95"][1],
        }
    )

original18 = pd.DataFrame(original_rows18)

display(
    original18.assign(
        Accuracy=lambda frame: frame["Accuracy"].map("{:.1%}".format),
        Lower=lambda frame: frame["Lower"].map("{:.1%}".format),
        Upper=lambda frame: frame["Upper"].map("{:.1%}".format),
    )
)

fig, ax = plt.subplots(figsize=(7.5, 4.2))

bars = ax.barh(
    original18["Method"],
    original18["Accuracy"],
    xerr=[
        original18["Accuracy"] - original18["Lower"],
        original18["Upper"] - original18["Accuracy"],
    ],
    capsize=4,
)

ax.bar_label(
    bars,
    labels=original18["Accuracy"].map("{:.1%}".format),
    padding=8,
)

ax.set(
    xlabel="Strict Hit@3",
    title=f"Original answer key: {hybrid18['cases']} eligible cases\nError bars: 95% Wilson intervals",
    xlim=(0, 1.08),
)

ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.2)
fig.tight_layout()
plt.show()
plt.close(fig)

display(
    Markdown(
        "Model-generated search terms improved retrieval on "
        "this benchmark. Finding the reference section in the "
        "top three is not the same as issuing a correct final "
        "citation or making a correct inspection decision."
    )
)

# %% [markdown]
# ### 18.3 B4: two-stage processing
#
# The batch experiment compares sending every report through
# stage 2 with sending only those that need the extra work.
#
# Calls were counted in an offline run. Monetary savings
# are estimates based on token counts and configured prices,
# not observed provider invoices.

# %%
saving18 = batch18["saving"]["measured_model_calls"]
cost_saving18 = batch18["saving"]["estimated_cost_usd_with_system_prompts"]

batch_rows18 = []

for label, key in (
    ("Every report", "every_report_through_stage2"),
    ("Two stages", "two_stages"),
):
    item = batch18[key]

    batch_rows18.append(
        {
            "Strategy": label,
            "Reports": item["reports"],
            "Stage 2 reports": item["reports_through_stage2"],
            "Offline model calls": item["measured"]["model_calls"],
            "Inspections": item["measured"]["inspections"],
            "RRI letters": item["measured"]["rri_letters"],
            "Estimated cost USD": item["estimated"]["with_system_prompts"]["cost_usd"],
        }
    )

batch_table18 = pd.DataFrame(batch_rows18)
display(batch_table18)

fig, ax = plt.subplots(figsize=(6.5, 3.5))

bars18 = ax.barh(
    batch_table18["Strategy"],
    batch_table18["Offline model calls"],
)

ax.bar_label(bars18, padding=5)

ax.set(
    xlabel="Recorded offline model calls",
    title=f"B4: selective stage 2 processing\n{saving18['saved_share']:.1%} fewer offline model calls",
    xlim=(0, batch_table18["Offline model calls"].max() * 1.15),
)

ax.invert_yaxis()
ax.grid(axis="x", alpha=0.2)
fig.tight_layout()
plt.show()
plt.close(fig)

display(
    Markdown(
        f"Two-stage processing saved **{saving18['saved']} calls "
        f"({saving18['saved_share']:.1%})**, with an estimated "
        f"cost saving of **{cost_saving18['saved_share']:.1%}**. "
        f"Inspection and RRI decisions changed on "
        f"{batch18['changes']['decisions_changed']} reports, "
        f"while {batch18['changes']['cited_standard_changed']} "
        "reports had different cited standards."
    )
)

display(
    Markdown(
        "B4 was rerun for the release with hybrid retrieval. "
        "The default notebook uses BM25 and may produce "
        "different stage 2 counts. Citation differences "
        "do not establish which citation is correct."
    )
)

# %% [markdown]
# ### 18.4 B6: does the citation critic catch errors?
#
# The team deliberately seeded incorrect citations to exercise
# the domain checks. The test measures expected-rule detection,
# not the accuracy of completed corrections.
#
# Correct reference citations were also checked to see whether
# the rules would wrongly challenge them.

# %%
detected18 = seeded18["overall"]["expected_rule_detection"]
false18 = seeded18["false_rejection"]

critic_rows18 = [
    {
        "Metric": label,
        "Hits": metric["hits"],
        "Total": metric["total"],
        "Rate": f"{metric['rate']:.1%}",
        "95% interval": (f"{metric['ci95'][0]:.1%} to {metric['ci95'][1]:.1%}"),
    }
    for label, metric in (
        ("Seeded errors detected", detected18),
        ("Reference citations wrongly challenged", false18),
    )
]

display(pd.DataFrame(critic_rows18))

rule_rows18 = []

for rule, results in seeded18["by_rule"].items():
    metric = results["expected_rule_detection"]

    rule_rows18.append(
        {
            "Rule": rule,
            "Detected": metric["hits"],
            "Seeded": metric["total"],
            "Rate": f"{metric['rate']:.1%}",
            "95% interval": (f"{metric['ci95'][0]:.1%} to {metric['ci95'][1]:.1%}"),
        }
    )

display(pd.DataFrame(rule_rows18))

breakdown18 = seeded18["false_rejection_breakdown"]

display(
    pd.DataFrame(
        [
            {
                "Outcome": name,
                "Count": metric["hits"],
                "Reference cases": metric["total"],
            }
            for name, metric in breakdown18.items()
        ]
    )
)

false_cases18 = [
    {
        "Case": item["case"],
        "Reference standard": item["primary"],
        "Extracted hazard": item["intake"]["hazard_type"],
        "Automatic fix requested": item["automatic_fix_requested"],
        "Triggered rules": ", ".join(issue["rule"] for issue in item["issues"]),
    }
    for item in seeded18["false_rejections"]
]

display(pd.DataFrame(false_cases18))

display(
    Markdown(
        f"The expected rules detected **{detected18['hits']}/"
        f"{detected18['total']} seeded errors**, but wrongly "
        f"challenged **{false18['hits']}/{false18['total']} "
        "reference citations**. Incorrect facts extracted by "
        "the offline Intake contributed to these false challenges. "
        "A successful targeted stress test does not establish "
        "perfect real-world error detection."
    )
)

# %% [markdown]
# ### 18.5 B7: measured retrieval on a separate slice
#
# B7 uses reports outside the original answer key to measure
# retrieval performance for the router.
#
# Only completed comparable evaluations are included.
# Gemini and the local Gemma model have no measured retrieval
# point for this slice. A missing measurement is not zero accuracy.

# %%
slice_rows18 = []

for name in ("offline", "gpt_nano", "claude"):
    metric = slice18["models"][name]

    assert metric["status"] == "complete"

    slice_rows18.append(
        {
            "Method": ("Offline hybrid" if name == "offline" else settings17.model(name).label),
            "Hits": metric["strict_at_3_hits"],
            "Cases": metric["eligible_reports"],
            "Accuracy": metric["strict_at_3"],
            "Lower": metric["strict_at_3_ci95"][0],
            "Upper": metric["strict_at_3_ci95"][1],
        }
    )

slice_table18 = pd.DataFrame(slice_rows18)

assert slice_table18["Cases"].eq(slice18["eligible_reports"]).all()

display(
    slice_table18.assign(
        Accuracy=lambda frame: frame["Accuracy"].map("{:.1%}".format),
        Lower=lambda frame: frame["Lower"].map("{:.1%}".format),
        Upper=lambda frame: frame["Upper"].map("{:.1%}".format),
    )
)

display(
    Markdown(
        f"The slice contains **{slice18['total_reports']} reports**. "
        f"Of these, {slice18['eligible_reports']} have an eligible "
        f"reference standard and {slice18['excluded_no_standard']} "
        "are excluded from strict retrieval scoring."
    )
)

fig, ax = plt.subplots(figsize=(7.5, 4.2))

bars = ax.barh(
    slice_table18["Method"],
    slice_table18["Accuracy"],
    xerr=[
        slice_table18["Accuracy"] - slice_table18["Lower"],
        slice_table18["Upper"] - slice_table18["Accuracy"],
    ],
    capsize=4,
)

for bar, rate in zip(
    bars,
    slice_table18["Accuracy"],
    strict=True,
):
    ax.text(
        rate / 2,
        bar.get_y() + bar.get_height() * 0.78,
        f"{rate:.1%}",
        ha="center",
        va="center",
        color="white",
        fontweight="bold",
    )

simple_bar18 = pareto18["accuracy_bars"]["simple"]

ax.axvline(
    simple_bar18,
    linestyle="--",
    label=f"Simple-case bar ({simple_bar18:.0%})",
)

ax.set(
    xlabel="Strict Hit@3",
    title=f"B7 retrieval: {slice18['eligible_reports']} eligible reports\nError bars: 95% Wilson intervals",
    xlim=(0, 1.08),
)

ax.xaxis.set_major_formatter(PercentFormatter(1))
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.2)
ax.legend(loc="upper right")
fig.tight_layout()
plt.show()
plt.close(fig)

# %% [markdown]
# ### 18.6 Paired comparisons
#
# Because the retrieval methods were evaluated on the same
# reports, the paired comparisons examine cases gained and lost.
# The saved McNemar results help distinguish improvement from
# the uncertainty associated with a small sample.

# %%
paired18 = slice18["paired_comparisons"]

if isinstance(paired18, dict):
    display(
        pd.DataFrame.from_dict(
            paired18,
            orient="index",
        )
    )
else:
    display(pd.DataFrame(paired18))

display(
    Markdown(
        "The comparisons are paired within B7. They should "
        "not be used to compare the original answer-key "
        "benchmark directly against the B7 sample. Statistical "
        "evidence and practical importance are separate questions."
    )
)

# %% [markdown]
# ### 18.7 B8: cost and accuracy
#
# B8 replays the router using the measured B7 results.
# It does not generate new model answers.
#
# The figure preserves actual historical costs and accuracy
# coordinates. When Claude and the router overlap, we show
# the router as an outlined marker rather than moving its point.

# %%
pareto_table18 = pd.DataFrame(pareto18["points"])

display(
    pareto_table18[["label", "hits", "cases", "accuracy", "ci95", "cost"]].assign(
        accuracy=lambda frame: frame["accuracy"].map("{:.1%}".format),
        ci95=lambda frame: frame["ci95"].map(lambda interval: f"{interval[0]:.1%} to {interval[1]:.1%}"),
        cost=lambda frame: frame["cost"].map("${:.6f}".format),
    )
)

fig, ax = plt.subplots(figsize=(8, 4.8))

for point in pareto18["points"]:
    rate = point["accuracy"]
    low, high = point["ci95"]

    if point["model"] == "router":
        ax.scatter(
            point["cost"],
            rate,
            s=190,
            facecolors="none",
            edgecolors="black",
            linewidths=1.5,
            label=point["label"],
            zorder=5,
        )
    else:
        ax.errorbar(
            point["cost"],
            rate,
            yerr=[[rate - low], [high - rate]],
            fmt="o",
            capsize=4,
            markersize=7,
            label=point["label"],
        )

ax.set(
    xlabel="Historical evaluation cost (USD)",
    ylabel="Strict Hit@3",
    title="B8: retrospective cost and accuracy comparison",
    ylim=(0, 1.05),
    xlim=(-0.004, pareto_table18["cost"].max() * 1.3),
)

router_marker18 = next(point for point in pareto18["points"] if point["model"] == "router")

ax.annotate(
    "Claude and router\nSame cost and accuracy",
    xy=(
        router_marker18["cost"],
        router_marker18["accuracy"],
    ),
    xytext=(-75, -75),
    textcoords="offset points",
    ha="center",
    fontsize=9,
    arrowprops={"arrowstyle": "->"},
)

ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.grid(alpha=0.2)
ax.legend(loc="upper left")
fig.tight_layout()
plt.show()
plt.close(fig)

router18 = pareto_table18.loc[pareto_table18["model"].eq("router")].iloc[0]

chosen18 = pareto_table18.loc[pareto_table18["model"].eq(pareto18["selected_model"])].iloc[0]

assert router18["accuracy"] == chosen18["accuracy"]
assert router18["cost"] == chosen18["cost"]

display(
    Markdown(
        f"The router matches **{chosen18['label']}** at "
        f"{router18['accuracy']:.1%} strict Hit@3 and "
        f"${router18['cost']:.6f} historical cost. "
        "It does not demonstrate an additional retrieval "
        "cost or accuracy advantage over that model."
    )
)

print("Additional API calls in B8:", pareto18["additional_api_calls"])
print("Additional API cost in B8:", pareto18["additional_api_cost"])

# %% [markdown]
# ### 18.8 What the results do and do not establish
#
# The evaluations support different claims:
#
# * The event classifier provides a useful first pass.
# * Selective processing can reduce model calls.
# * Domain rules catch deliberately seeded citation errors.
# * Measured retrieval accuracy is more defensible than priors.
#
# The saved limitations below explain why these results do
# not establish independent end-to-end decision accuracy.

# %%
display(pd.DataFrame({"B8 evaluation limitations": pareto18["limitations"]}))

display(
    Markdown(
        "**Decision implication:** preserve human approval and "
        "inspect the evidence behind every important citation. "
        "The project demonstrates a decision-support workflow, "
        "not autonomous regulatory enforcement."
    )
)
