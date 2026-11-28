# Owner: Khoa (issue #38). Edge cases and the limits of automated checks.

# %% [markdown]
# ## 19. Edge cases (Khoa)
#
# A useful decision-support system must handle incomplete
# information and incorrect citations, not just clear reports.
#
# The following demonstrations use the project's offline Intake,
# citation index and domain checks. Synthetic inputs are identified
# as such, and historical B6 results are read from the saved files.

# %%
from safereport import offline
from safereport.domain import check_citation
from safereport.schemas import IntakeResult


# A synthetic narrative, not a report from the evaluation set.
short_narrative19 = "An employee was injured."

short_facts19 = IntakeResult.model_validate(
    offline.intake(
        {
            "report_id": "NOTEBOOK-EDGE-SHORT",
            "narrative": short_narrative19,
        }
    )
)

display(
    pd.Series(
        {
            "Narrative": short_narrative19,
            "Activity": short_facts19.activity,
            "Hazard": short_facts19.hazard_type,
            "Event code": short_facts19.event_code or "Not supplied",
            "Confidence": short_facts19.confidence,
            "Questions": "\n".join(short_facts19.missing_facts),
        }
    ).to_frame("Intake result")
)

assert short_facts19.activity == "unknown"
assert short_facts19.missing_facts

display(
    Markdown(
        "**Interpretation:** the narrative does not establish "
        "what caused the injury or what work the employee was "
        "performing. Intake identifies information to request. "
        "The displayed confidence is the offline default when "
        "no classifier confidence is supplied, not a measured "
        "probability of correctness."
    )
)

# %% [markdown]
# ### 19.1 Run the short narrative through the crew
#
# The previous cell examined Intake in isolation.
# We now send the same narrative through the actual LangGraph
# workflow using a new thread, separate from the approved
# Texas batch.
#
# This remains an offline demonstration. We inspect the output
# without automatically approving any proposed action.

# %%
edge_config19 = run_config()

assert edge_config19["configurable"]["thread_id"] != config["configurable"]["thread_id"]

edge_trace19 = []
edge_interrupts19 = []

for update in graph.stream(
    {"request": short_narrative19},
    edge_config19,
    stream_mode="updates",
):
    for node, change in update.items():
        if node == "__interrupt__":
            edge_interrupts19.extend(item.value for item in change)
            continue

        edge_trace19.append(
            {
                "Node": node,
                "Output fields": ", ".join((change or {}).keys()),
            }
        )

edge_state19 = graph.get_state(edge_config19).values

display(pd.DataFrame(edge_trace19))

if edge_interrupts19:
    display(Markdown("**Human input requested:**"))
    display(edge_interrupts19)

if edge_state19.get("answer"):
    display(Markdown(edge_state19["answer"]))

if edge_state19.get("issues"):
    display(pd.DataFrame(edge_state19["issues"]))

display(
    Markdown(
        "The output above is what the current offline graph "
        "actually produced. A suggested standard, if present, "
        "does not establish that the standard applies to this "
        "incomplete narrative."
    )
)

# %% [markdown]
# **Limitation observed in the offline run:** Intake identifies
# missing facts, but the complete workflow can still return an
# irrelevant citation without stopping for clarification.
# In the development run at commit 0e28feb, the short narrative
# produced section 1910.142 (temporary labor camps), even though
# the narrative provides no evidence of that hazard or setting.
# The existence check alone cannot establish applicability.
# A future improvement would require clarification or withhold
# a citation when the available facts are insufficient.
#
# ### 19.2 Invented citation
#
# A plausible-looking regulation number is not necessarily
# a real OSHA standard.
#
# We use an invented Part 1910 citation, following the same
# negative control used in B6, and check it against the actual
# eCFR index used by the Decision critic.
#
# A real standard is included as a positive control.

# %%
citation_cases19 = {
    "Existing standard": "1910.147",
    "Invented standard": "1910.999(z)",
}

citation_rows19 = []

for label, citation in citation_cases19.items():
    exists = services.citations.exists(citation)

    citation_rows19.append(
        {
            "Case": label,
            "Citation": citation,
            "Exists in eCFR index": exists,
            "Existence check": "Pass" if exists else "Reject",
        }
    )

display(pd.DataFrame(citation_rows19))

assert services.citations.exists(citation_cases19["Existing standard"])
assert not services.citations.exists(citation_cases19["Invented standard"])

display(
    Markdown(
        "**Interpretation:** the invented citation fails "
        "the existence check. Passing this check establishes "
        "that a citation exists in the loaded index, not that "
        "it is relevant to a particular injury."
    )
)

# %% [markdown]
# ### 19.3 A valid citation can still be inappropriate
#
# Existence and relevance are different checks.
# The following synthetic narrative describes clearing a
# machine jam. We compare a general machine-guarding citation
# with the energy-control requirements considered by the
# project's domain rules.

# %%
jam_narrative19 = (
    "An employee was clearing a jam in a conveyor when the machine started and caught the employee's hand."
)

jam_facts19 = IntakeResult.model_validate(
    offline.intake(
        {
            "report_id": "NOTEBOOK-EDGE-JAM",
            "narrative": jam_narrative19,
        }
    )
)

display(
    pd.Series(
        {
            "Narrative": jam_narrative19,
            "Activity": jam_facts19.activity,
            "Hazard": jam_facts19.hazard_type,
            "Missing information": "\n".join(jam_facts19.missing_facts),
        }
    ).to_frame("Intake result")
)

jam_citations19 = ["1910.212", "1910.147"]
jam_checks19 = []

for citation in jam_citations19:
    findings = check_citation(
        jam_facts19,
        citation,
        "",
        "31",
    )

    jam_checks19.append(
        {
            "Citation": citation,
            "Exists": services.citations.exists(citation),
            "Triggered rules": ", ".join(issue.rule for issue in findings) or "None",
            "Suggestions": "; ".join(issue.suggestion for issue in findings) or "None",
        }
    )

display(pd.DataFrame(jam_checks19))

assert any(
    issue.rule == "energy_control"
    for issue in check_citation(
        jam_facts19,
        "1910.212",
        "",
        "31",
    )
)

display(
    Markdown(
        "Both standards can exist while the domain check "
        "raises a relevance issue. Energy control is an "
        "important consideration when servicing or clearing "
        "a machine jam. The final legal applicability still "
        "depends on the facts and human review."
    )
)

# %% [markdown]
# ### 19.4 When upstream facts are wrong
#
# Citation rules depend on the facts supplied by Intake.
# The B6 evaluation found cases where correct reference
# citations were challenged because the offline Intake
# misinterpreted the narrative.
#
# We inspect a recorded false challenge, not a new experiment.

# %%
edge_b619 = json.loads((REPO_DIR / "eval/results/seeded_checks.json").read_text())

false_cases19 = edge_b619["false_rejections"]

assert false_cases19

example19 = next(item for item in false_cases19 if item["automatic_fix_requested"])

explanations19 = {item["case"]: item["interpretation"] for item in edge_b619["false_rejection_analysis"]}

display(
    pd.Series(
        {
            "Recorded B6 case": example19["case"],
            "Reference citation": example19["primary"],
            "Extracted activity": example19["intake"]["activity"],
            "Extracted hazard": example19["intake"]["hazard_type"],
            "Automatic fix requested": example19["automatic_fix_requested"],
            "Post-evaluation interpretation": explanations19[example19["case"]],
        }
    ).to_frame("Historical evidence")
)

display(pd.DataFrame(example19["issues"]))

display(
    Markdown(
        f"B6 recorded **{len(false_cases19)} false challenges**. "
        "The example shows why the critic must not be treated "
        "as an infallible correction mechanism. A domain rule "
        "can operate as designed while its upstream facts "
        "are incorrect."
    )
)

# %% [markdown]
# ### 19.5 Preserve the approved Texas workflow
#
# The edge-case graph used a separate thread. The following
# check verifies that the earlier Texas decisions and
# approval history were not changed by that demonstration.

# %%
texas_after19 = graph.get_state(config).values

assert (
    texas_after19["findings"]["triage"]["plan"]["decisions"]
    == state["findings"]["triage"]["plan"]["decisions"]
)

assert texas_after19["decision_log"] == state["decision_log"]

assert all(type(backend).__name__ == "OfflineBackend" for backend in services.router.backends.values())

print("PASS: Texas decisions preserved.")
print("PASS: Texas approval history preserved.")
print("PASS: All model backends remain offline.")

display(
    Markdown(
        "**Takeaway:** missing information, citation existence, "
        "citation relevance and upstream fact quality are "
        "different problems. SafeReport combines automated "
        "checks with human oversight rather than assuming "
        "that one check guarantees a correct decision."
    )
)
