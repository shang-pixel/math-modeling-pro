---
name: math-modeling-pro
description: >-
  End-to-end mathematical modeling competition workflow (CUMCM / MCM / ICM / APMCM)
  optimized for sharp modeling, publication-grade typography and data visualization,
  natural de-AI academic prose, and strict anti-overthinking discipline. Use when
  solving math modeling problems, building simulations and ablation plots, writing
  or polishing competition papers (LaTeX / Typst / publication HTML-to-PDF), or
  auditing layout and AI-writing tells.
---

# Math Modeling Pro

Solve mathematical modeling problems with **analytical sharpness, publication-grade layout and figures, restrained human academic prose, and strict anti-overthinking discipline**.

## 0. Anti-Overthinking Protocol (Read First, Always Obey)

Never spiral into endless refactors, bloated multi-round verification loops, or heavy multi-agent ceremony unless explicitly asked. Enforce these hard caps:

| Phase | Hard Cap | Stop Condition |
| :--- | :--- | :--- |
| **1. Problem & Math Design** | **1 focused pass** | Every sub-problem has explicit model equations, implicit constraints checked, and complexity/convergence plan. |
| **2. Code & Experiments** | **1 build + max 2 fix/opt rounds** | Core results, ablations, and `results/frozen_numbers.json` generated and verified once (`exit 0`). |
| **3. Figures & Flowcharts** | **1 render + max 1 visual QA fix** | `plot_kit.py` overlap check passes and quick PNG read shows zero clipping/overlap. |
| **4. Paper & De-AI Polish** | **1 draft + 1 editorial pass** | `paper_audit.py` passes layout/margin/De-AI/number-lock checks; **STOP immediately on pass**. |

- **No speculative scope creep**: Do not invent extra sub-models, duplicate code into 100-page PDF appendices, or spin up multi-agent swarms unless the user explicitly invokes `/teamwork`.
- **Single Source of Truth**: Freeze all numerical outputs into `results/frozen_numbers.json` before writing prose. Never hand-retype or re-round numbers differently across abstract, tables, and text.
- **Progressive Disclosure**: Read only the reference file needed for the current phase (see table below); never load all references upfront.

---

## 1. Four-Phase Execution Workflow

### Phase 1: Sharp Modeling Before Coding
Read [references/modeling-and-anti-overthinking.md](references/modeling-and-anti-overthinking.md) before finalizing models.

1. **Extract Implicit Physical/Observation Invariants First**: Ask what an observation *already proves* about unknown parameters (e.g., detection at distance $r \implies R_{\text{eff}} \ge \max(R_{\min}, r)$) before writing conservative numerical bounds.
2. **Closed-Form / Exact Structure Before Brute-Force Grid**: Prefer analytical optima, exact convex/half-plane cuts, or provable contraction/coverage certificates (e.g., quadtree continuous certificates) over brute-force weighted heuristics with arbitrary magic weights.
3. **Coupled Optimization Over Naive Two-Stage**: When exploration and exploitation share movement or resource budgets, evaluate joint rolling scheduling / shared reuse rather than strictly decoupled "phase 1 then phase 2" baselines.
4. **Honest Scope Limits**: Never fabricate official platform/live-test results; leave unexecuted live-test tables cleanly marked `待实测` / `Pending` with reproducible client commands.

### Phase 2: Reproducible Computation & Multi-Dimensional Evidence
1. Organize cleanly inside the project directory: `src/`, `scripts/`, `results/`, `figures/`, `paper/`.
2. Beyond baseline runs, always generate **decision-grade evidence** (keep runtimes fast, seconds to ~1 minute):
   - **Module Ablations**: Quantify the delta of each major design choice (e.g., disable shared reuse, switch joint to phased scheduling) rather than only varying problem parameters.
   - **Boundary & Stress Regimes**: Test worst-case geometries and multiple error patterns (smooth, positive-bias, negative-bias, zonal/clustered), reporting **median, 95% quantile, and worst-case** alongside the mean.
3. Dump every cited metric into `results/frozen_numbers.json`.

### Phase 3: Publication-Grade Figures & Structural Diagrams
Read [references/plotting-and-data-rigor.md](references/plotting-and-data-rigor.md) and import [scripts/plot_kit.py](scripts/plot_kit.py).

1. **Separate Data Figures from Structural Diagrams**:
   - **Structural Diagrams** (mandatory at least 1 overall technical roadmap + 1–2 algorithm flowcharts for complex sub-problems): render as crisp vector SVG / TikZ, never ugly ASCII boxes.
   - **Data Figures** (target 6–10 high-information figures covering every sub-problem): use ≥ 3 distinct chart families (e.g., geometric overlay with zoom inset, paired sensitivity/quantile plot, dot+mean+CI ablation chart, trajectory+time breakdown).
2. **Hard Visual Rules**:
   - Set final print `figsize` in cm/inches directly (`layout="constrained"`, never `tight_layout()` after it); no internal suptitles (captions live in the paper).
   - Use colorblind-safe Okabe-Ito / Paul Tol palettes + redundant marker/linestyle encoding; forbid 3D bars/pies, `jet`/`rainbow`, and fake dual-Y correlations.
   - Export 300-DPI PNG + vector SVG/PDF via atomic write (`export_pub_figure`), inspect rendered previews once, fix any overlap, then stop.

### Phase 4: Publication Paper Layout & De-AI Editorial Pass
Read [references/paper-layout-engine.md](references/paper-layout-engine.md) and [references/de-ai-academic-writing.md](references/de-ai-academic-writing.md).

1. **3-Tier Layout Engine Cascade** (probe environment once; pick highest available):
   - **Tier 1 (Best)**: `xelatex` / `lualatex` using [templates/cumcm_main.tex](templates/cumcm_main.tex) (`ctexart` + `booktabs` + `amsmath`), or `typst` if installed.
   - **Tier 2 (Zero-LaTeX Fallback, Publication Look)**: HTML + [templates/paper_publication.css](templates/paper_publication.css) + KaTeX-rendered TeX equations + strict `booktabs` three-line tables (`nowrap` on narrow label columns!) + inline vector SVG diagrams -> Headless Edge/Chrome PDF. **Never** ship raw HTML boxed gray tables or mismatched Unicode math!
   - **Tier 3**: Native `.docx` with OMML math when Word format is explicitly required.
2. **Body vs. Appendix Balance**:
   - Target a rich, airy **22–28 page main body** (within the 30-page CUMCM cap) — write the **Abstract LAST** anchored in `frozen_numbers.json`.
   - Keep PDF Appendix concise (supporting file manifest + key core algorithm pseudocode/snippets); put full multi-thousand-line source code in `支撑材料.zip` unless full code printing is explicitly mandated.
   - Include a brief **AI 工具使用声明** (AI-use disclosure) when required by contest rules.
3. **1-Pass Evidence-Locked De-AI Polish**:
   - Reconstruct by *scientific reasoning* (problem -> failure mode -> requirement -> design -> controlled evidence -> boundary), never by *code execution chronology* or internal workflow logs (strip `reports/`, `scripts/`, gate labels).
   - Strip hype/AI-tells (`极速/骤降/完美/赋能/不难发现/值得注意的是/综上所述`, decorative `——`, repetitive `**要点**：` triplets), calibrate every verb to its evidence, and explicitly state non-optimality & boundary caveats.
   - **Never alter locked numbers, signs, units, formulas, or verified citations.**

---

## 2. Final Single-Command Verification Gate

Run [scripts/paper_audit.py](scripts/paper_audit.py) once after compiling the final paper:

```powershell
python "<SKILL_ROOT>/scripts/paper_audit.py" --source "<PAPER_SRC>" --pdf "<PAPER_PDF>" --frozen "<PROJECT_ROOT>/results/frozen_numbers.json" --max-body-pages 30
```

Fix any reported hard errors (margins < 2.5 cm, body page overflow, leaked internal paths, unreferenced figures, broken citations, high-severity AI hype words, or missing frozen numbers), re-compile once, re-run audit once, and deliver.

---

## 3. Progressive Loading Guide (Load Only What You Need)

| When You Are Doing... | Load This File |
| :--- | :--- |
| Formulating models, proofs, or checking iteration budgets | [references/modeling-and-anti-overthinking.md](references/modeling-and-anti-overthinking.md) |
| Designing figures, choosing chart types, or writing plotting code | [references/plotting-and-data-rigor.md](references/plotting-and-data-rigor.md) + [scripts/plot_kit.py](scripts/plot_kit.py) |
| Choosing LaTeX vs HTML-PDF layout, three-line tables, SVG roadmaps | [references/paper-layout-engine.md](references/paper-layout-engine.md) + `templates/` |
| Drafting or de-AI polishing Chinese/English academic prose | [references/de-ai-academic-writing.md](references/de-ai-academic-writing.md) |
| Running final PDF geometry, De-AI, and number-lock audit | [scripts/paper_audit.py](scripts/paper_audit.py) |
