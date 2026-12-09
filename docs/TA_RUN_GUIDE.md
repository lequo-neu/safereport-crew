# Running SafeReport Crew on a new machine

Everything here runs offline, with no API key and no cost. A clean install of main at f2397ca (the
source in the submission zip) was tested on 8 Dec 2026 on macOS with Python 3.12. The times below come
from that run.

## What you need first

* Python 3.11, 3.12 or 3.13. Python 3.14 is refused by `pyproject.toml`.
* About 3 GB of free disk: 1.8 GB for the virtual environment, about 300 MB for data and indexes.
* Internet for the install, the eCFR download and the embedding model (all free, no key).
* A browser, to download the OSHA file (OSHA blocks scripted downloads).

## Steps

Open a terminal in the repository folder: `safereport-crew/` in the submission zip, or a clone of
https://github.com/lequo-neu/safereport-crew.

**1. Create the environment** (about 1 minute)

macOS or Linux:

```bash
python3.12 -m venv .venv
```

```bash
source .venv/bin/activate
```

Windows (PowerShell, not tested by the team): `py -3.12 -m venv .venv`, then `.venv\Scripts\Activate.ps1`.

**2. Install** (30 s with a warm cache, a few minutes on a new machine)

```bash
python -m pip install --upgrade pip
```

```bash
pip install -e ".[dev,embeddings]"
```

On Linux without a GPU, install the CPU build of torch first. Otherwise pip pulls the CUDA build,
which is several GB:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

**3. Download the OSHA reports in a browser**

* Open https://www.osha.gov/sites/default/files/January2015toNovember2025.zip (16 MB).
* Put the zip in `data/raw/`. It can stay zipped.
* Do not use the "Download the full SIR data set" button. It now gives the December 2025 release,
  which the build does not read.

**4. Build the data and indexes**

```bash
safereport build-data && safereport fetch-ecfr && safereport build-index && safereport train-baseline
```

| Step | Result | Time on the test run |
|---|---|---|
| `build-data` | 105,996 reports written | 2 s |
| `fetch-ecfr` | Part 1910 as of 2026-11-10, 6.7 MB | 2 s |
| `build-index` | 14,872 regulation passages and 105,996 narratives embedded | about 2.5 min on an Apple M5; longer on a laptop without a GPU |
| `train-baseline` | OIICS codes for 105,996 reports | 4 s |

`build-index` downloads the embedding model BAAI/bge-small-en-v1.5 once (about 130 MB).

**5. Check**

```bash
safereport check
```

The last three lines must read `Reports: ready`, `Indexes: ready` and `Baseline: ready`.

**6. Run the tests** (optional, about 1 minute)

```bash
python -m pytest -q
```

Expected: `583 passed, 7 skipped`. The 7 skipped tests need the `models` extra (the API
clients), which the offline run does not use.

**7. Run the crew from the command line** (about 10 s)

```bash
safereport ask "Plan this week's inspections with 40 inspector days." --answer state=Texas --approve
```

The run ends with `Optimizer: 20 inspections, 11 letters, 40 of 40 days` and
`Decision critic: every citation, number and rule checks out; 4 left for a person to check`.

**8. Open the app**

```bash
safereport ui
```

Then open http://localhost:7860, keep Texas and 40 inspector days, and click **Load week**. You
should see 31 reports, 9 Category 1, 20 proposed inspections and 11 RRI letters. The five minute
tour is in [README.md](../README.md#quick-start-for-a-ta).

## If something goes wrong

| Symptom | Fix |
|---|---|
| `pip` says the Python version is not supported | use Python 3.11 to 3.13 |
| `build-data` finds no file | the zip must be named `January2015toNovember2025.zip` (or the CSV of the same name) and sit in `data/raw/` |
| port 7860 is in use | `safereport ui --port 7870`, then open http://localhost:7870 |
| `safereport: command not found` | the environment is not active; run `source .venv/bin/activate` again |
| `build-index` is slow | expected on a CPU only machine; let it finish once, later runs reuse the indexes |
| no time to install | the Colab notebook runs the same steps with no key: https://colab.research.google.com/drive/1__kLK2nQvcwKwpiUyyZYZDQTZfPZzb_g |

## What not to do

* No `.env` file and no `--live` flag are needed. Without `--live`, no model is called and nothing
  costs money.
* GPT 5 nano is retired by OpenAI on 11 Dec 2026. This only affects `--live` runs, not the
  offline run above.
