# ResiSizer Studio — Part I research workbench

**Release status: executable software prototype, EDA integration unvalidated.** The packaged benchmark catalog contains published baseline statistics, not local measurements. No trained ASIC checkpoint, local ground-truth labels, or validated optimized chip is bundled. Do not represent the catalog or software unit tests as original ASIC experiment results.

## Fast demo on Windows
1. Install Python 3.10–3.12 from python.org (with Tcl/Tk). Extract this ZIP.
2. Double-click `OPEN_STUDIO.bat` or run `py app/studio.py`. The catalog and source provenance work offline with the Python standard library.
3. Open a real audit directory to show actual placement, gate slack, candidate proxy and measured STA changes. Step/Play replay recorded candidate evaluations. Load `ranked.json` to inspect actual model predictions. Until an audit is performed these views have no data; there is deliberately no fabricated replay.
4. `Run EDA audit` starts an external OpenROAD process with a JSON configuration. On Windows, use WSL2 for the backend and preferably run the UI through WSLg (`python3 app/studio.py`); native Windows UI is for catalog/replay unless a compatible native OpenROAD executable is available. Windows execution was not tested.

## Real benchmark setup (Linux/WSL2)
Use the official ICCAD 2024 contest repository and its pinned OpenROAD/CircuitOps submodules. Read its README and follow its Docker or local build instructions:
```
git clone --recursive https://github.com/ASU-VDA-Lab/2024_ICCAD_Contest_Gate_Sizing_Benchmark.git
```
Run the upstream evaluator first to establish that your installation reproduces its baseline. The contest uses placed ASAP7 designs, with global-route RC and legalization in its evaluator. ResiSizer's initial experiment instead uses a single-corner placement-RC snapshot; do not directly compare its timing to the published contest numbers unless settings match. Keep a manifest of design commit, tool version, corner, units, SDC, RC assumptions, clock settings, and sample seed.

Prepare an OpenROAD setup Tcl file per design, following `app/setup.example.tcl`. Use the upstream setup helper to load correct Liberty/LEF/DEF/SDC; alternatively save a placed ODB after loading. For the official repository layout, `python app/prepare_contest.py /path/to/repo NV_NVDLA_partition_m configs/nvdla_m --pairs /path/to/reviewed_pairs.tsv --family nvdla --openroad /path/to/openroad` generates the setup and manifest; `--clone` can fetch the repository if absent. It records the repository commit. All paths must be absolute Linux paths if running under WSL. `setup.tcl` must load one complete placed design, configure RC, and estimate parasitics. Do not use an unplaced design. The prototype uses native OpenDB/STA rather than CircuitOps tables because it needs fresh state after candidate swaps; CircuitOps remains a planned compatibility layer. The OpenROAD Tcl interface is version dependent; integration must be smoke-tested on the selected release before large audits.

Install ML dependencies in a virtual environment:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 1 — Review candidate pairs
`app/pairs.py` proposes combinational upsizing pairs from matching Liberty pin names/order and literal output functions; it excludes several special/sequential cell categories. It interpolates characterized rise/fall tables at a **user-selected common reference slew/load** and uses worst arc delay difference. Choose reference values within the library table ranges and in the library's units. `--time-scale` converts table delay to the same units as the STA Tcl UI (check `report_units`). Example command pattern (substitute actual values):
```
python app/pairs.py /path/to/corner/*.lib --slew REFERENCE_SLEW --load REFERENCE_LOAD --time-scale SCALE --out proposed.tsv
```
The generated TSV is **not automatically certified legal**. Review against `report_equiv_cells` and the technology rules; remove clock, dont-use/dont-touch, forbidden Vt changes, differing footprint and incompatible master variants. Save approved rows as `reviewed_pairs.tsv`. This is intentionally conservative. The generator requires Liberty parser dependency and was not run on a real library here.

### Step 2 — Audit, before training
Copy `app/config.example.json` to a config per design, set setup/pairs paths and executable. Run:
```
python app/engine.py configs/nvdla_m.json results/nvdla_m
python app/analysis.py results/nvdla_m
```
The engine extracts placement, graph and baseline negative-slack paths, generates candidates and executes apply/measure/revert in a single EDA process. It checks the master and rollback timing; failures stop the run. `extract.log` and `audit.log` preserve raw backend output. The analytical proxy estimates global TNS improvement from the fixed set of violating paths and a reference-point characterized delay gain. It ignores changing critical paths, upstream loads and unobserved endpoints; it is a transparent weak-to-moderate analytical baseline, **not OpenROAD's internal delay estimator**. The audit quantifies ranking regret, error and candidate validation cost. If there is little regret, reconsider ML before training.

### Step 3 — Train and test
Audit at least three distinct circuit families; avoid family overlap across train/validation/test. Each directory is one design state. The manifest must identify a circuit family; training rejects family overlap between splits. Example split (after producing the directories):
```
python app/model.py --train results/nvdla_m results/nvdla_p results/mempool --validation results/aes --test results/ariane --out results/models
```
The model trains direct and residual MLP/GNN variants. The GNN uses separate forward/backward mean aggregation, three layers, width 64, ReLU and Huber loss; train-only normalization, validation checkpoint selection, held-out ranking evaluation. This is a simplified cell-level MPNN inspired by the heterogeneous timing-graph literature, not a reproduction of the original HGNN. It does not implement the full pin-level heterogeneous graph or PyTorch Geometric; native PyTorch index_add avoids extra dependencies. Outputs: checkpoints, predictions and ranking metrics. Calibration is the validation 90th percentile absolute error, a heuristic not a guarantee of coverage on another design. Model-size and depth ablations and classical ML comparison remain to be executed.

### Step 4 — Single-move optimization experiment
```
python app/optimize.py configs/ariane.json results/opt_analytical --mode analytical --area-cap 1.0
python app/optimize.py configs/ariane.json results/opt_adaptive --mode adaptive --checkpoint results/models/gnn_residual.pt --area-cap 1.0
```
`--area-cap` is a maximum single-cell area increment in the Liberty area units; choose it using the actual design policy, not the example value blindly. The optimizer tests a fixed or adaptive budget and commits one positive-TNS move that does not worsen setup/hold worst slack and satisfies the supplied area cap. It rechecks timing before writing a candidate ODB/netlist. It is **not physical signoff**: placement legality, electrical slew/cap constraints, leakage, multi-corner behavior and equivalence verification are not enforced yet. No full iterative closure or native OpenROAD baseline runner is claimed. Use the official evaluator to legalize, route, extract and verify outputs; compare matched transformation scope and clock constraints. Full runtime includes extraction/inference/EDA startup; audit per-trial time alone does not.

## Research and deliverables
- H1: Compare analytical, direct and residual models on identical held-out labels.
- H2: Compare MLP versus directional MPNN (same features, design split).
- H3: Compare fixed versus adaptive budgets at matched quality; uncertainty calibration and overhead must be reported. Do not infer speedup from pruning percentage.
- `report/iiest-it-btech-template`: unchanged official class, edited content. Fill supervisor, HOD, group details, confirm semester, obtain genuine signatures. Compile `latexmk -pdf main.tex` or upload to Overleaf. A prebuilt bibliography (`main.bbl`) is included; where BibTeX is unavailable run `pdflatex main.tex` twice.
- `ResiSizer_PartI.pptx`: 13-slide evaluation deck. `VIVA.md`: demo sequence and defenses.
- `results/software_tests.txt`: actual unit-test log. `results/published.json`: cited public benchmark values, not reproduced.

## Tests executed in the authoring environment
Python compilation, four core unit tests, and a headless Tk GUI startup. No OpenROAD binary, no network benchmark retrieval, no actual STA labels or ASIC model training. The external tool adapter, Liberty parser and optimizer are not end-to-end validated. No custom C++.
