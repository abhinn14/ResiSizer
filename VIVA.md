# Demo & viva guide

## Before 10:30 AM, 1 December 2026
- Fill group and supervisor/HOD details in the official thesis template, recompile, obtain signatures and print.
- Copy the 13-slide PPTX to the venue computer; carry the ZIP and compiled PDF as backups.
- Open the desktop app. If you have completed real audits on your machine, load their output directory and replay. If not, show the official benchmark catalog and architecture, not a fake live run.

## 90-second pitch
Gate sizing changes drive strength without changing the intended Boolean function. Existing estimators are efficient but may misrank candidates because of electrical dependencies and path switching. We propose measuring that gap first, then comparing analytical, direct neural and residual neural predictions, and selectively validating candidates using OpenSTA. The delivered workbench and software modules implement the proposed experiment interface; the published benchmark catalog establishes target scale. Real local EDA results are pending because the backend was unavailable in the development environment.

## Difficult questions
**Why not C++?** OpenROAD is already native; Python orchestrates native STA and PyTorch. Profiling, not language prestige, decides whether native extensions are required.
**Why GNN?** Fan-in loading and fan-out propagation are directional; compare the graph branch with an MLP under identical data and splits. The present model is cell-level and simplified, not an exact HGNN reproduction.
**What is the label?** Global TNS after minus before a single actual library-cell replacement, measured by STA on the same constrained design. No synthetic labels are accepted as research data.
**What is the analytical baseline?** Fixed-path endpoint slack improvement using characterized reference-slew/load table interpolation. It is not the native OpenROAD heuristic; native comparison is pending.
**Why residual?** Preserve physical prior and learn its systematic error. Same target units on both branches; compare against direct prediction and raw proxy.
**What if it fails?** Quantify ranking regret and runtime overhead, report conditions of failure and revise the hypothesis. Publication is not guaranteed.
**What is novel?** Proposed combination of residual prediction and adaptive validation; novelty and efficacy are not established. Literature review and ablation required.
**Does STA mean signoff?** No. Single-corner placement-RC timing is an approximation. Need physical legality, electrical checks, power, equivalence and routed multi-corner validation.
**Where are actual results?** Published baseline values and executed software tests only in this release. Original EDA experiment requires benchmark/tool installation. Never claim an unexecuted result.
