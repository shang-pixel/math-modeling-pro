# Publication-Grade Plotting & Data Rigor Guide

Synthesized from `scientific-visualization` (K-Dense), `math-modeling-skill/tools/figure` (XiaoMaColtAI), and `B091` exemplary figures.

## 1. Five-Line Figure Contract (Before Writing Plot Code)

Before generating any figure, lock these 5 items in mind (15 seconds, no bureaucracy):
1. **Claim**: What single argument does this figure defend?
2. **Chart Type**: Chosen strictly by data shape & claim (see matrix below); never repeat the same chart type across the whole paper.
3. **Uncertainty & Raw Evidence**: State exact metric (SD / 95% bootstrap CI / 10%–90% quantile / min–max) and replication unit $n$; show individual layout/case dots or paired lines alongside means whenever $n \le 50$.
4. **Physical Print Size**: Set exact `width_cm × height_cm` matching the paper text width (~`15.0–15.6 cm` on A4 with 27 mm margins) so text renders at true **8–9 pt** with zero post-scaling distortion.
5. **No Internal Big Titles**: Omit figure-level `suptitle`; put the formal title in the paper caption (`图 X ...`). Keep panel titles crisp (`(a) 共享观测消融`).

## 2. Chart Selection & Pitfall Interception

### Recommended Chart Mix (Aim for ≥ 3 Distinct Families per Paper)
- **Geometric / Spatial Structure**: 2D domain/feasible-region overlay + **zoomed-in inset** (`add_zoom_inset`) showing fine detail (e.g., 20 m clearance circle inside a 1800 m arena).
- **Module Ablation**: **Horizontal stacked time breakdown** (move / measure / switch / clear) OR **strip dot plot + group mean bar + 95% CI** showing per-scenario variation clearly.
- **Parameter / Error Sensitivity**: **Paired trajectory / slope plot** (thin gray lines connecting identical base layouts across settings + bold colored mean + 10%–90% quantile bars), proving whether a gain is consistent or driven by outliers.
- **Trade-off / Scaling**: **Pareto scatter** (success rate vs. cost, or diameter vs. move time) with direct callout labels instead of cluttered legends.
- **Multi-Scenario Distributions**: **Boxplot / stripplot** with annotated median & P95/max (never plain bar chart of means without spread!).

### Automatic Pitfall Rejections
| Pitfall | Why It Fails Review | Required Fix |
| :--- | :--- | :--- |
| Mean bar chart for $n < 10$ or skewed data | Hides distribution & outliers | Dot/strip plot + mean bar or boxplot |
| Dual Y-axis with unrelated scales | Creates fake visual correlation | Stacked vertically aligned subplots sharing X-axis |
| 3D bars or 3D pie charts | Perspective distorts values | 2D sorted horizontal bar or 2D heatmap |
| `jet` / `rainbow` colormaps | Non-uniform perceptual brightness; fails grayscale | `viridis`, `cividis`, `RdBu_r` (diverging) |
| Color-only series encoding | Fails grayscale print & colorblind readers | Color + distinct marker + distinct linestyle (or direct label) |
| Cluttered legend overlapping data | Looks sloppy/amateur | Put legend cleanly above figure (`ncol=3..4`, `frameon=False`) or outside right |
| Calling `tight_layout()` after `constrained` | Breaks spacing and clips labels | Always use `layout="constrained"` only |

## 3. Colorblind-Safe Academic Palettes (Built into `scripts/plot_kit.py`)

- **Okabe-Ito (Default Qualitative)**: Blue `#0072B2`, Vermilion `#D55E00`, Bluish Green `#009E73`, Orange `#E69F00`, Purple `#CC79A7`, Sky Blue `#56B4E9`, Slate `#4D4D4D`.
- **Paul Tol Muted (Clean Journal Feel)**: Indigo `#332288`, Teal `#44AA99`, Sand `#DDCC77`, Rose `#CC6677`, Cyan `#88CCEE`, Wine `#882255`, Olive `#999933`.

## 4. Fast 1-Pass Visual QA Checklist

After exporting via `plot_kit.export_pub_figure(fig, stem, formats=("png", "svg"), dpi=300)`:
1. Check `plot_kit.audit_axes_overlap(fig)` output (catches text/legend/tick collisions programmatically).
2. Open the exported PNG once with `read_file` and inspect:
   - Any missing Chinese glyphs (tofu boxes `□□`)?
   - Any axis label, tick number, or legend colliding with data or clipped at borders?
   - Are font sizes legible at actual A4 print width (no tiny 4 pt sub-labels)?
   - Are units explicitly written on every axis (e.g., `总虚拟时间 / s` or `东向坐标 x (m)`)?
3. Fix only concrete visual defects, re-export once, and stop.
