"""Publication-grade scientific plotting toolkit for mathematical modeling papers.

Dependencies: matplotlib, numpy (standard scientific stack; no seaborn/pandas required).
Features:
- Colorblind-safe Okabe-Ito and Paul Tol palettes with redundant marker/linestyle cycles
- True physical print dimensions (cm -> inches) with `layout="constrained"`
- Windows/macOS/Linux Chinese + STIX math font auto-configuration
- Ready-made recipes for high-impact competition figures:
  * Module ablation strip-dot + mean bar + 95% bootstrap CI (`plot_ablation_dots`)
  * Paired parameter/error sensitivity with gray per-layout trajectories (`plot_paired_sensitivity`)
  * Horizontal stacked time/cost breakdown (`plot_stacked_breakdown`)
  * Zoomed geometry inset (`add_zoom_inset`)
- Programmatic bounding-box overlap & clipping audit (`audit_axes_overlap`)
- Atomic multi-format export (`export_pub_figure`) preventing Windows Errno 22 locks
"""

from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import ConnectionPatch

CM_TO_INCH = 1.0 / 2.54

OKABE_ITO = [
    "#0072B2",  # blue
    "#D55E00",  # vermilion
    "#009E73",  # bluish green
    "#E69F00",  # orange
    "#CC79A7",  # reddish purple
    "#56B4E9",  # sky blue
    "#4D4D4D",  # dark slate
]

PAUL_TOL_MUTED = [
    "#332288",  # indigo
    "#44AA99",  # teal
    "#CC6677",  # rose
    "#DDCC77",  # sand
    "#88CCEE",  # cyan
    "#882255",  # wine
    "#999933",  # olive
]

PALETTES: dict[str, list[str]] = {
    "okabe_ito": OKABE_ITO,
    "paul_tol": PAUL_TOL_MUTED,
}

MARKERS = ["o", "s", "^", "D", "v", "P", "X"]
LINESTYLES = ["-", "--", "-.", ":", (0, (5, 1)), (0, (3, 1, 1, 1))]


def _available_font_names() -> set[str]:
    return {f.name for f in font_manager.fontManager.ttflist}


def setup_pub_style(
    lang: str = "zh",
    palette: str = "okabe_ito",
    base_pt: float = 8.5,
) -> list[str]:
    """Configure Matplotlib rcParams for crisp publication figures."""
    colors = PALETTES.get(palette, OKABE_ITO)
    installed = _available_font_names()

    if lang.lower().startswith("zh"):
        # Put complete CJK+Latin fonts FIRST to prevent missing-glyph warnings in Matplotlib.
        zh_sans_candidates = [
            "Noto Sans SC",
            "Microsoft YaHei",
            "PingFang SC",
            "SimHei",
            "DengXian",
            "SimSun",
        ]
        zh_serif_candidates = [
            "Noto Serif SC",
            "SimSun",
            "STSong",
            "Songti SC",
            "Microsoft YaHei",
        ]
        chosen_sans = [f for f in zh_sans_candidates if f in installed]
        chosen_serif = [f for f in zh_serif_candidates if f in installed]
        sans_list = chosen_sans + ["DejaVu Sans"]
        serif_list = chosen_serif + ["Times New Roman", "DejaVu Serif"]
        primary_family = "sans-serif"
    else:
        sans_list = ["Arial", "Helvetica", "DejaVu Sans"]
        serif_list = ["Times New Roman", "DejaVu Serif"]
        primary_family = "sans-serif"

    mpl.rcParams.update(
        {
            "font.family": primary_family,
            "font.serif": serif_list,
            "font.sans-serif": sans_list,
            "mathtext.fontset": "stix",
            "axes.unicode_minus": False,
            "font.size": base_pt,
            "axes.titlesize": base_pt + 0.5,
            "axes.labelsize": base_pt,
            "xtick.labelsize": base_pt - 0.5,
            "ytick.labelsize": base_pt - 0.5,
            "legend.fontsize": base_pt - 0.8,
            "axes.linewidth": 0.75,
            "axes.edgecolor": "#334155",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": "#e2e8f0",
            "grid.linewidth": 0.5,
            "grid.linestyle": "--",
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.major.size": 3.0,
            "ytick.major.size": 3.0,
            "lines.linewidth": 1.4,
            "lines.markersize": 4.5,
            "legend.frameon": False,
            "savefig.facecolor": "white",
            "savefig.edgecolor": "white",
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
            "axes.prop_cycle": mpl.cycler(color=colors),
        }
    )
    return colors


def make_figure(
    width_cm: float = 15.2,
    height_cm: float = 7.8,
    nrows: int = 1,
    ncols: int = 1,
    **kwargs,
):
    """Create a Matplotlib figure sized directly in physical centimeters."""
    kwargs.setdefault("layout", "constrained")
    fig, axes = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=(width_cm * CM_TO_INCH, height_cm * CM_TO_INCH),
        **kwargs,
    )
    return fig, axes


def bootstrap_ci(
    values: Sequence[float],
    n_boot: int = 5000,
    ci: float = 95.0,
    seed: int = 2026,
) -> tuple[float, float, float]:
    """Return (mean, low, high) percentile bootstrap confidence interval."""
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return (float("nan"), float("nan"), float("nan"))
    mean_val = float(np.mean(arr))
    if arr.size == 1:
        return (mean_val, mean_val, mean_val)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, arr.size, size=(n_boot, arr.size))
    boot_means = np.mean(arr[idx], axis=1)
    alpha = (100.0 - ci) / 2.0
    lo, hi = np.percentile(boot_means, [alpha, 100.0 - alpha])
    return (mean_val, float(lo), float(hi))


def plot_ablation_dots(
    ax: plt.Axes,
    labels: Sequence[str],
    groups: Sequence[Sequence[float]],
    ylabel: str = "相对基准耗时变化 / %",
    show_ci: bool = True,
    zero_line: bool = True,
    seed: int = 2026,
) -> None:
    """Plot per-scenario dots + bold mean bar + optional 95% bootstrap CI."""
    rng = np.random.default_rng(seed)
    xs = np.arange(len(labels))
    if zero_line:
        ax.axhline(0.0, color="#64748b", linewidth=0.8, linestyle="-", zorder=1)

    for i, vals in enumerate(groups):
        arr = np.asarray(vals, dtype=float)
        jitter = rng.uniform(-0.14, 0.14, size=arr.size)
        ax.scatter(
            xs[i] + jitter,
            arr,
            s=18,
            color="#64748b",
            alpha=0.55,
            edgecolors="none",
            zorder=2,
            label="单布局样本" if i == 0 else None,
        )
        mean_v, lo, hi = bootstrap_ci(arr, seed=seed + i)
        ax.hlines(
            mean_v,
            xs[i] - 0.24,
            xs[i] + 0.24,
            colors=OKABE_ITO[1],
            linewidth=2.2,
            zorder=4,
            label="布局均值" if i == 0 else None,
        )
        if show_ci and arr.size > 1:
            ax.vlines(xs[i], lo, hi, colors=OKABE_ITO[0], linewidth=1.3, zorder=3)
            ax.hlines([lo, hi], xs[i] - 0.06, xs[i] + 0.06, colors=OKABE_ITO[0], linewidth=1.1, zorder=3)
        ax.annotate(
            f"{mean_v:+.2f}%",
            xy=(xs[i], max(float(np.max(arr)), hi if show_ci else mean_v)),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7.5,
            color="#1e293b",
        )

    ax.set_xticks(xs)
    ax.set_xticklabels(labels)
    ax.set_ylabel(ylabel)
    ax.margins(y=0.18)


def plot_paired_sensitivity(
    ax: plt.Axes,
    x_vals: Sequence[float],
    matrix_by_layout: np.ndarray,
    xlabel: str,
    ylabel: str,
    default_idx: int | None = None,
    show_quantiles: bool = True,
) -> None:
    """Plot thin gray paired trajectories per layout + bold mean & 10-90% quantile bars.

    `matrix_by_layout` shape: (n_layouts, len(x_vals)).
    """
    mat = np.asarray(matrix_by_layout, dtype=float)
    xs = np.asarray(x_vals, dtype=float)
    ax.axhline(0.0, color="#94a3b8", linewidth=0.7, linestyle="--", zorder=1)

    for row in mat:
        ax.plot(xs, row, color="#cbd5e1", linewidth=0.75, alpha=0.85, zorder=2)

    means = np.mean(mat, axis=0)
    if show_quantiles and mat.shape[0] >= 3:
        q10 = np.percentile(mat, 10, axis=0)
        q90 = np.percentile(mat, 90, axis=0)
        ax.vlines(xs, q10, q90, color=OKABE_ITO[0], linewidth=1.2, alpha=0.65, zorder=3)

    ax.plot(xs, means, color=OKABE_ITO[0], marker="o", linewidth=1.6, zorder=4)
    if default_idx is not None and 0 <= default_idx < len(xs):
        ax.scatter(
            [xs[default_idx]],
            [means[default_idx]],
            color="#111827",
            marker="D",
            s=30,
            zorder=5,
        )

    ax.set_xticks(xs)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.margins(y=0.18)


def plot_stacked_breakdown(
    ax: plt.Axes,
    labels: Sequence[str],
    components: Mapping[str, Sequence[float]],
    xlabel: str = "平均总虚拟时间 / s",
    palette: Sequence[str] | None = None,
) -> None:
    """Horizontal stacked bar breakdown (e.g., move / measure / switch / clear)."""
    colors = list(palette) if palette else OKABE_ITO
    y = np.arange(len(labels))
    left = np.zeros(len(labels), dtype=float)

    for idx, (comp_name, vals) in enumerate(components.items()):
        arr = np.asarray(vals, dtype=float)
        color = colors[idx % len(colors)]
        bars = ax.barh(y, arr, left=left, height=0.48, label=comp_name, color=color, edgecolor="white", linewidth=0.5)
        for j, (b, v) in enumerate(zip(bars, arr)):
            if v > 0.12 * float(np.max(left + arr + 1e-9)):
                ax.text(
                    left[j] + v / 2.0,
                    b.get_y() + b.get_height() / 2.0,
                    f"{v:.0f}",
                    ha="center",
                    va="center",
                    fontsize=7.2,
                    color="white" if idx in (0, 1, 2, 4, 6) else "#111827",
                )
        left = left + arr

    for j, total in enumerate(left):
        ax.text(total + max(left) * 0.015, y[j], f"{total:.1f}", ha="left", va="center", fontsize=8.0, color="#111827")

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel(xlabel)
    ax.set_xlim(0.0, float(np.max(left)) * 1.15)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.18), ncol=min(len(components), 4))


def add_zoom_inset(
    ax: plt.Axes,
    bounds: Sequence[float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    edge_color: str = "#475569",
) -> plt.Axes:
    """Add a clean zoomed inset axes inside `ax` with subtle border connectors."""
    axins = ax.inset_axes(bounds)
    axins.set_xlim(*xlim)
    axins.set_ylim(*ylim)
    for spine in axins.spines.values():
        spine.set_visible(True)
        spine.set_edgecolor(edge_color)
        spine.set_linewidth(0.7)
    axins.tick_params(labelsize=6.5, length=2.0)
    ax.indicate_inset_zoom(axins, edgecolor=edge_color, alpha=0.6, linewidth=0.7)
    return axins


def audit_axes_overlap(fig: plt.Figure) -> list[str]:
    """Programmatically check for clipped text or overlapping annotations/legends."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fig_bbox = fig.get_window_extent(renderer=renderer)
    issues: list[str] = []

    for ax_idx, ax in enumerate(fig.axes):
        boxes: list[tuple[str, mpl.transforms.Bbox]] = []
        for txt in ax.texts:
            if not txt.get_visible() or not txt.get_text().strip():
                continue
            bb = txt.get_window_extent(renderer=renderer)
            if bb.width <= 0 or bb.height <= 0:
                continue
            label = f"ax[{ax_idx}] text({txt.get_text().strip()[:16]!r})"
            if (
                bb.x0 < fig_bbox.x0 - 1.5
                or bb.x1 > fig_bbox.x1 + 1.5
                or bb.y0 < fig_bbox.y0 - 1.5
                or bb.y1 > fig_bbox.y1 + 1.5
            ):
                issues.append(f"CLIPPED: {label} extends outside figure bounds")
            boxes.append((label, bb))

        leg = ax.get_legend()
        if leg is not None and leg.get_visible():
            lbb = leg.get_window_extent(renderer=renderer)
            boxes.append((f"ax[{ax_idx}] legend", lbb))
            if (
                lbb.x0 < fig_bbox.x0 - 1.5
                or lbb.x1 > fig_bbox.x1 + 1.5
                or lbb.y0 < fig_bbox.y0 - 1.5
                or lbb.y1 > fig_bbox.y1 + 1.5
            ):
                issues.append(f"CLIPPED: ax[{ax_idx}] legend extends outside figure bounds")

        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                name_a, bb_a = boxes[i]
                name_b, bb_b = boxes[j]
                if bb_a.overlaps(bb_b):
                    inter_w = min(bb_a.x1, bb_b.x1) - max(bb_a.x0, bb_b.x0)
                    inter_h = min(bb_a.y1, bb_b.y1) - max(bb_a.y0, bb_b.y0)
                    min_area = min(bb_a.width * bb_a.height, bb_b.width * bb_b.height)
                    if min_area > 0 and (inter_w * inter_h) / min_area > 0.15:
                        issues.append(f"OVERLAP: {name_a} <-> {name_b}")
    return issues


def export_pub_figure(
    fig: plt.Figure,
    out_stem: str | Path,
    formats: Sequence[str] = ("png", "svg"),
    dpi: int = 300,
    close: bool = True,
) -> list[Path]:
    """Atomically write figure formats via temporary files to avoid Windows file locks."""
    stem_path = Path(out_stem)
    stem_path.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fmt in formats:
        ext = fmt.lower().lstrip(".")
        target = stem_path.with_suffix(f".{ext}")
        fd, tmp_name = tempfile.mkstemp(prefix=f".{stem_path.name}_", suffix=f".{ext}", dir=str(stem_path.parent))
        os.close(fd)
        try:
            save_kw = {"format": ext, "facecolor": "white"}
            if ext in ("png", "jpg", "jpeg", "tif", "tiff"):
                save_kw["dpi"] = dpi
            fig.savefig(tmp_name, **save_kw)
            os.replace(tmp_name, target)
            written.append(target)
        except Exception:
            if os.path.exists(tmp_name):
                os.remove(tmp_name)
            raise
    if close:
        plt.close(fig)
    return written


def _run_demo(out_dir: Path) -> int:
    setup_pub_style(lang="zh", palette="okabe_ito")
    fig, axes = make_figure(width_cm=15.4, height_cm=6.2, nrows=1, ncols=2)

    rng = np.random.default_rng(2026)
    ablation_groups = [
        rng.normal(16.4, 4.2, size=10),
        rng.normal(9.8, 3.0, size=10),
        rng.normal(47.8, 5.1, size=10),
    ]
    plot_ablation_dots(
        axes[0],
        labels=["阶段式调度", "关闭共享观测", "冗余站布局"],
        groups=ablation_groups,
    )
    axes[0].set_title("(a) 单模块消融耗时变化")

    x_vals = [60, 80, 100]
    paired_mat = np.column_stack(
        [
            rng.normal(-0.4, 1.8, size=10),
            np.zeros(10),
            rng.normal(-0.2, 1.4, size=10),
        ]
    )
    plot_paired_sensitivity(
        axes[1],
        x_vals=x_vals,
        matrix_by_layout=paired_mat,
        xlabel="共享基线长度 / m",
        ylabel="相对默认配置变化 / %",
        default_idx=1,
    )
    axes[1].set_title("(b) 单因素参数配对敏感性")

    issues = audit_axes_overlap(fig)
    paths = export_pub_figure(fig, out_dir / "plot_kit_demo", formats=("png", "svg"), dpi=300)
    print("Exported:", [str(p) for p in paths])
    print("Overlap issues:", issues if issues else "NONE")
    return 0 if not issues else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publication plotting toolkit smoke test.")
    parser.add_argument("--demo-out", type=Path, required=True, help="Directory for demo output files.")
    args = parser.parse_args()
    raise SystemExit(_run_demo(args.demo_out))
