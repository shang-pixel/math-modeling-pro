# Modeling Sharpness & Anti-Overthinking Playbook

Distilled from post-mortems comparing standard agent solutions against National First Prize (CUMCM) exemplary papers.

## 1. Five-Minute First-Principles Sharpness Audit (Before Coding)

Before writing a single line of solver code, run these four checks in 5 minutes:

1. **Implicit Information Check (Do NOT Throw Away Physics)**
   - Ask: *"What inequality or bound does an already-observed event imply about unknown parameters?"*
   - *Classic Failure Mode*: Treating an unknown parameter $R \in [R_{\min}, R_{\max}]$ solely at its worst-case lower bound $R_{\min}$ even after an observation at distance $r > R_{\min}$ has already proved $R \ge \max(R_{\min}, r)$. Throwing away $R \ge r$ shrinks the feasible candidate region by >50% and destroys closed-form optima.
2. **Closed-Form / Structural Reduction Before Grid Search**
   - Ask: *"By convexity, symmetry, or monotonicity, does the continuum extremum occur on a finite set of corners/endpoints?"*
   - Reducing a 2D minimax problem to 4 endpoint evaluations yields exact analytical solutions with **zero arbitrary heuristic weights** (avoid inventing `0.60 * A + 0.40 * B + 0.05 * C` when a clean parameter-free minimax formulation exists).
3. **Joint Coupled Scheduling Over Naive Two-Stage Decomposition**
   - Ask: *"Are Phase 1 (search/explore) and Phase 2 (solve/clear) consuming the same physical budget (distance, time, battery)?"*
   - Strictly finishing all global scanning before acting on discovered targets routinely costs **+15% to +35%** extra travel/cost. Prefer:
     - **Unified rolling open-path TSP / 2-opt** over *both* remaining exploration nodes and active targets;
     - **Movable coverage nodes** (pull each scan point toward the agent's current position within its valid coverage ball/set);
     - **Shared short baselines & en-route reuse** (one short perpendicular move serving multiple active targets simultaneously);
     - **Early stopping & clearance-margin shifting** (stop on upper-bound count completion; stop at the nearest point inside the safe tolerance disk rather than walking to the center).
4. **Continuous / Finite-Step Certificates Over Point Sampling**
   - Point-grid validation ("verified on a 20 m grid") is weak compared to:
     - **Quadtree / convex-hull cell certificates**: if all 4 corners of cell $B$ lie strictly inside a convex valid set, the entire continuum cell is certified with zero gaps;
     - **Geometric contraction proofs**: prove per-step uncertainty radius shrinks by $r_{k+1} \le q r_k$ ($q < 1$), yielding an explicit finite-step upper bound on total actions.

## 2. Anti-Overthinking Execution Rules

Overthinking in math modeling manifests as: (a) infinite tweaking of minor hyperparameters for 0.5% gains, (b) excessive multi-round verification loops, (c) writing massive defensive scaffolding that bloats runtime and appendices, and (d) obsessing over low-value edge cases while ignoring a 25% structural algorithmic improvement.

### Concrete Stopping & Budgeting Rules

1. **80/20 Structural Priority**: Only iterate on an algorithm if a structural change promises **≥ 5% improvement** on the primary objective or fixes a real feasibility/constraint violation. Reject micro-tuning loops (< 1% change).
2. **Hard Iteration Caps**:
   - **Modeling**: 1 design pass -> lock equations.
   - **Algorithm Implementation**: 1 clean implementation + at most **2** optimization/fix rounds.
   - **Experiments**: Run one deterministic script (`seed=2026`) covering baseline + 2–3 key module ablations + boundary/error-mode stress tests -> freeze into `results/frozen_numbers.json`.
   - **Figure Polish**: Render once -> inspect PNG once -> max **1** layout fix round.
   - **Prose De-AI**: 1 focused rewrite pass -> run `paper_audit.py` -> fix hard flags -> **STOP**.
3. **One Command Per Verification**: Combine syntax check, unit sanity, and metric freeze into one verification run after your final edit; never re-run passing tests without new edits.
4. **No Ceremonial Subagent Overhead**: Stay in direct single-agent execution for standard problems; only delegate parallel subagents when genuinely independent large workloads justify it or when the user explicitly requests `/teamwork`.
5. **Keep Appendix Lean**: Put full multi-thousand-line codebases in `支撑材料.zip`. Include only the **file manifest** and **concise core algorithm listings** in the PDF appendix (unless the user explicitly asks to print every line of code in the PDF).
