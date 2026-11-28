# Owner: Hamad and Khoa together (issue #38). Summary.

# %% [markdown]
# ## 20. Summary
#
# * The notebook installed SafeReport Crew at a pinned commit, loaded OSHA's public file and built the
#   data and indexes with the project's own commands.
# * It ran one real week of Texas reports through the seven agents offline: the Planner asked for the
#   missing state, stage 1 coded every report without a model, stage 2 branches read the unclear ones,
#   the Optimizer planned the inspector days, the Writer drafted from recorded facts only, the critic
#   checked the work, and a person asked for a change and approved.
# * No API key was read and no model was called; the offline rules stand in for the models.
#
# ### What the evaluation adds
#
# The original benchmark tests whether model-generated terms
# improve retrieval. The Basic-stage experiments then examine
# selective processing, citation checks and measured routing.
#
# These evaluations support individual components of the system.
# They do not establish independent end-to-end accuracy or
# replace the Area Director's judgement.

# %%
display(
    pd.DataFrame(
        [
            {
                "Finding": "B4: fewer offline model calls",
                "Evidence": f"{saving18['saved_share']:.1%}",
                "Implication": "Use selective stage 2 processing",
            },
            {
                "Finding": "B6: seeded citation errors detected",
                "Evidence": f"{detected18['hits']}/{detected18['total']}",
                "Implication": "Check citations against domain rules",
            },
            {
                "Finding": "B6: reference citations wrongly challenged",
                "Evidence": f"{false18['hits']}/{false18['total']}",
                "Implication": "Review upstream facts before corrections",
            },
            {
                "Finding": "B7: best measured retrieval accuracy",
                "Evidence": f"{chosen18['accuracy']:.1%}",
                "Implication": "Use measured accuracy rather than priors",
            },
            {
                "Finding": "B8: additional inference cost",
                "Evidence": f"${pareto18['additional_api_cost']:.2f}",
                "Implication": "Replay saved results without paid calls",
            },
        ]
    )
)

# %% [markdown]
# ### Final interpretation
#
# SafeReport combines deterministic tools, retrieval, model
# routing, optimization and human approval. Its value is in
# making the proposed decisions and their supporting evidence
# inspectable.
#
# The router matches the strongest measured retrieval model
# on B7; it does not demonstrate additional retrieval savings
# over that model. Other model-step accuracies remain priors.
#
# The offline edge cases demonstrate why missing facts,
# nonexistent citations and incorrect factual interpretations
# require different checks.
#
# SafeReport is a decision-support prototype, not an autonomous
# regulatory enforcement system.
#
# More: the [README](https://github.com/lequo-neu/safereport-crew#readme) (results and limits), and
# `safereport ui` for the full app.
