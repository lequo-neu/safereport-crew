# Owner: Khoa (issue #38). Model selection and measured routing accuracy.

# %% [markdown]
# ## 17. The model router (Khoa)
#
# SafeReport separates model selection from agent execution.
# Different tasks require different levels of accuracy, and the
# router balances configured cost against the difficulty of a case.
#
# This notebook registers offline backends only. Model names
# represent routing slots, while measured accuracy comes from
# the historical B7 evaluation.

# %%
from safereport.config import STEP_TYPES
from safereport.router import Signals, difficulty


router17 = services.router
settings17 = services.settings
results_dir = REPO_DIR / "eval" / "results"

assert set(router17.backends) == {model.name for model in settings17.models}

assert all(type(backend).__name__ == "OfflineBackend" for backend in router17.backends.values())

b7_results = json.loads((results_dir / "router_slice.json").read_text())

b8_results = json.loads((results_dir / "router_pareto.json").read_text())

points17 = {point["model"]: point for point in b8_results["points"]}

model_rows17 = []

for model in settings17.models:
    model_rows17.append(
        {
            "Model": model.label,
            "Provider": model.provider,
            "Model ID": model.model_id,
            "Roles": ", ".join(model.roles),
            "Input USD / 1M": (model.prices[0] if model.prices else "Unknown"),
            "Output USD / 1M": (model.prices[1] if model.prices else "Unknown"),
            "Verified": model.checked_on,
        }
    )

display(pd.DataFrame(model_rows17))

print("Pinned repository:", COMMIT)
print("All registered backends are offline.")
print("Configured prices are not notebook charges.")

# %% [markdown]
# ### 17.1 Measured accuracy versus prior assumptions
#
# A prior is an initial assumption about model performance.
# It must not be presented as an observed evaluation result.
#
# B7 measured retrieval on a separate labelled slice outside
# the original answer key. When measurements are available for
# a step, the router considers those models before unmeasured
# priors. Other steps still depend on their configured priors.

# %%
accuracy_rows17 = []

for model in settings17.models:
    for step_type in STEP_TYPES:
        accuracy, prior = router17.accuracy(model, step_type)

        accuracy_rows17.append(
            {
                "Model": model.label,
                "Step": step_type,
                "Accuracy": accuracy,
                "Basis": "Prior" if prior else "Measured",
            }
        )

accuracy17 = pd.DataFrame(accuracy_rows17)

accuracy17["Display"] = accuracy17.apply(
    lambda row: f"{row['Accuracy']:.1%} ({row['Basis']})",
    axis=1,
)

display(
    accuracy17.pivot(
        index="Model",
        columns="Step",
        values="Display",
    ).reindex(columns=list(STEP_TYPES))
)

for model in settings17.models:
    measured = model.measured.get("retrieve")

    if measured is not None:
        assert abs(measured - points17[model.name]["accuracy"]) < 1e-12

display(
    Markdown(
        f"B7 contains **{b7_results['total_reports']} reports**, "
        f"including **{b7_results['eligible_reports']}** "
        "with an eligible reference standard. "
        "Configured retrieval measurements agree with the "
        "saved B8 comparison."
    )
)

# %% [markdown]
# ### 17.2 Routing thresholds and uncertainty
#
# The router considers low Intake confidence, disagreement,
# close retrieval scores and critic rejection when selecting
# the difficulty of a case.
#
# These configured accuracy bars are selection criteria,
# not guarantees of achieved accuracy.

# %%
rules17 = settings17.router

display(
    pd.DataFrame(
        [
            {
                "Difficulty": level,
                "Accuracy bar": f"{bar:.0%}",
            }
            for level, bar in rules17.bar.items()
        ]
    )
)

display(
    pd.Series(
        {
            "Minimum confidence": rules17.min_confidence,
            "Minimum retrieval margin": rules17.min_retrieval_margin,
            "Retries per model": rules17.retries_per_model,
            "Backoff (seconds)": rules17.backoff_seconds,
            "Cooldown (seconds)": rules17.cooldown_seconds,
            "Fallback order": " -> ".join(rules17.fallback_order),
        }
    ).to_frame("Configuration")
)

# %% [markdown]
# ### 17.3 Exercise the production routing policy
#
# The following synthetic scenarios represent clear,
# uncertain and difficult cases.
#
# Lowest cost selects the cheapest model that clears the
# accuracy bar, or the strongest eligible model if none does.
# Best quality selects the strongest eligible model.
# Private mode restricts selection to the local model.
#
# Router.choose() selects a model without calling its backend.

# %%
confidence17 = rules17.min_confidence
margin17 = rules17.min_retrieval_margin

scenarios17 = {
    "Clear": Signals(
        intake_confidence=(1 + confidence17) / 2,
        retrieval_margin=margin17 * 2,
    ),
    "Low confidence": Signals(
        intake_confidence=confidence17 / 2,
        retrieval_margin=margin17 * 2,
    ),
    "Multiple uncertainties": Signals(
        intake_confidence=confidence17 / 2,
        disagreement=True,
        retrieval_margin=margin17 / 2,
        critic_rejected=True,
    ),
}

selection_rows17 = []

for scenario, signals in scenarios17.items():
    for step_type in STEP_TYPES:
        for mode in ("lowest_cost", "best_quality", "private"):
            choice = router17.choose(step_type, signals, mode=mode)

            if mode == "private":
                assert choice.model.is_local

            selection_rows17.append(
                {
                    "Scenario": scenario,
                    "Difficulty": difficulty(signals, settings17),
                    "Step": step_type,
                    "Mode": mode,
                    "Model": choice.model.label,
                    "Basis": ("Prior" if choice.based_on_prior else "Measured"),
                    "Reason": choice.reason,
                }
            )

selections17 = pd.DataFrame(selection_rows17)

display(
    selections17.pivot(
        index=["Scenario", "Difficulty", "Step"],
        columns="Mode",
        values="Model",
    )
)

display(
    selections17.loc[
        selections17["Step"].eq("retrieve") & selections17["Mode"].ne("private"),
        ["Scenario", "Mode", "Model", "Basis", "Reason"],
    ]
)

# %% [markdown]
# ### 17.4 Historical B8 routing replay
#
# B8 tested synthetic signal combinations in two routing modes.
# The counts below are read from the saved decisions.
#
# Its retrieval accuracy and cost reuse the historical B7
# measurements. This is not an independent live experiment.

# %%
decisions17 = pd.DataFrame(b8_results["routing_decisions"])

display(
    decisions17.groupby(["mode", "difficulty", "selected_model"]).size().rename("Decisions").reset_index()
)

display(decisions17.groupby("mode").size().rename("Signal combinations").to_frame())

selected17 = b8_results["selected_model"]
router_point17 = points17["router"]
selected_point17 = points17[selected17]

assert decisions17["selected_model"].eq(selected17).all()
assert router_point17["accuracy"] == selected_point17["accuracy"]
assert router_point17["cost"] == selected_point17["cost"]
assert b8_results["additional_api_calls"] == 0

display(
    Markdown(
        f"All **{len(decisions17)} decisions** selected "
        f"`{selected17}`. The router matches its strict Hit@3 "
        f"of **{router_point17['accuracy']:.1%}** "
        f"({router_point17['hits']}/{router_point17['cases']}) "
        f"and historical cost of **${router_point17['cost']:.6f}**."
    )
)

display(
    Markdown(
        "No measured retrieval model clears the configured bars. "
        "The replay therefore demonstrates selection of the "
        "strongest measured retrieval model, not additional "
        "retrieval savings or independent end-to-end accuracy. "
        "Potential savings in other steps remain prior-based."
    )
)

# %% [markdown]
# ### 17.5 Model slots in the Texas demonstration
#
# The completed Texas workflow records its selected model slots
# in the trace. These are agent trace records, not billable calls.

# %%
trace17 = pd.DataFrame(state["trace"])

model_trace17 = trace17[trace17["model"].notna() & trace17["model"].ne("")]

if model_trace17.empty:
    print("No model-slot trace records.")
else:
    display(model_trace17.groupby(["agent", "model"]).size().rename("Trace records").reset_index())

print("Configured fallback:", " -> ".join(rules17.fallback_order))
print("Part 17 requested no additional backend inference.")
