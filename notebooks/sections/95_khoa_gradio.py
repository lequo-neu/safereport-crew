# Owner: Khoa (issue #38). Interactive offline application.

# %% [markdown]
# ## 21. Explore the SafeReport Crew application
#
# The earlier cells show the workflow and its evaluation
# step by step. This final part opens the same Gradio
# application used in the project.
#
# The application uses separate offline services and
# session storage, so interacting with it does not change
# the Texas workflow already demonstrated above.
#
# Try the following:
#
# * Load the Texas week with 40 inspector days.
# * Select a report and inspect its supporting evidence.
# * Open Ask the crew and enter an injury narrative or
#   a question about the data.
# * Open AI controls and evaluation to inspect the
#   routing and evaluation evidence.
#
# On Colab, the interface uses a temporary Gradio share
# connection. Offline refers to model inference, not to
# the network connection used to display the interface.
# The link expires when the runtime stops. Rerun this
# cell to reopen the application.
#
# Use public OSHA reports only. Do not enter private
# information, credentials or confidential narratives
# into the temporary shared interface.

# %%
from safereport.app import CSS, build_app, tab_script, theme
from safereport.graph import load_services
from safereport.router import OfflineBackend
from safereport.views import Crew


# Close the previous interface when this cell is rerun.
previous_app21 = globals().get("demo_app21")
if previous_app21 is not None:
    previous_app21.close()

demo_services21 = load_services(
    mode="lowest_cost",
    dense=USE_EMBEDDINGS,
    live=False,
)

assert demo_services21.router.backends
assert all(isinstance(backend, OfflineBackend) for backend in demo_services21.router.backends.values()), (
    "The application must use offline backends."
)

demo_crew21 = Crew.start(
    demo_services21,
    folder=REPO_DIR / "outputs" / "notebook_gradio",
)

demo_app21 = build_app(demo_crew21)

demo_app21.launch(
    share=IN_COLAB,
    inline=IN_COLAB,
    prevent_thread_lock=True,
    theme=theme(),
    css=CSS,
    head=tab_script(),
    allowed_paths=[str(demo_crew21.folder / "downloads")],
)

print("SafeReport Crew application launched.")
print("PASS: All application model backends are offline.")
