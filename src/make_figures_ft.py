"""Draw the fine-tuning figures from the rescored results (completed labels).

Reads   results/rescored.csv and results/rescored_by_cell.csv (written by src.rescore)
Writes  figures/fig4_finetune_recall.{png,pdf}        base vs fine-tuned, by item type
        figures/fig5_seen_vs_heldout.{png,pdf}        training links vs held-out links
        figures/fig6_named_questions.{png,pdf}        control questions that name PCOS

Each fine-tuned bar is the mean of three training seeds (13, 21, 34); its whisker spans the
lowest and highest seed. The base model has no seed, so its bar has no whisker.

Usage:
    python -m src.make_figures_ft
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

from .make_figures import INK, MUTED, SURFACE, save, style

# Colour follows the item type, as in figures 1-3. Named questions take a fourth hue.
HUE = {"B": "#2a78d6", "C": "#eb6834", "A": "#1baf7a", "N": "#6250d6"}
FORMATS = {"raw": "Raw record", "summary": "Summary"}
SEED_RUNS = lambda fmt: [f"ft_{fmt}", f"ft_{fmt}_seed21", f"ft_{fmt}_seed34"]


def tint(colour, keep=0.32):
    r, g, b = to_rgb(colour)
    return tuple(1 - keep * (1 - c) for c in (r, g, b))


def pair(ax, x, base, seeds, colour, width=0.36):
    """One before/after pair: pale bar = base model, solid bar = fine-tuned mean."""
    mean = sum(seeds) / len(seeds)
    ax.bar(x - width / 2, base * 100, width * 0.92, color=tint(colour), edgecolor=colour,
           linewidth=0.9, zorder=2)
    ax.bar(x + width / 2, mean * 100, width * 0.92, color=colour, edgecolor=SURFACE,
           linewidth=0.8, zorder=2)
    lo, hi = min(seeds), max(seeds)
    if hi > lo:
        ax.errorbar(x + width / 2, mean * 100, yerr=[[(mean - lo) * 100], [(hi - mean) * 100]],
                    color=INK, linewidth=0.8, capsize=2, zorder=3)
    ax.text(x - width / 2, base * 100 + 1.5, f"{base * 100:.0f}", ha="center", va="bottom",
            fontsize=7.5, color=INK)
    ax.text(x + width / 2, hi * 100 + 1.5, f"{mean * 100:.0f}", ha="center", va="bottom",
            fontsize=7.5, color=INK)


def key(fig):
    handles = [Patch(facecolor=tint(MUTED), edgecolor=MUTED, label="Base model"),
               Patch(facecolor=MUTED, edgecolor=SURFACE,
                     label="Fine-tuned (mean of 3 seeds; whisker = lowest to highest seed)")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8.5,
               handlelength=1.6, columnspacing=1.8)


def main():
    out = Path("figures")
    out.mkdir(exist_ok=True)
    by_type = pd.read_csv("results/rescored.csv")
    by_cell = pd.read_csv("results/rescored_by_cell.csv")
    by_type = by_type[by_type["labels"] == "completed"]
    by_cell = by_cell[by_cell["labels"] == "completed"]

    def t_val(run, fmt, typ, metric):
        r = by_type[(by_type.run == run) & (by_type.condition == fmt) & (by_type.type == typ)]
        return float(r[metric].iloc[0])

    def c_val(run, fmt, cell, split, metric):
        r = by_cell[(by_cell.run == run) & (by_cell.condition == fmt) & (by_cell.cell == cell)
                    & (by_cell.link_split == split)]
        return float(r[metric].iloc[0])

    # ---- Figure 4: base vs fine-tuned by item type ----
    groups = [("B", "Linked topic,\nfact present\n(n = 87)"), ("C", "Linked topic,\ntwin record\n(n = 45)"),
              ("A", "Unlinked\ntopic\n(n = 48)")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
    for ax, (fmt, title) in zip(axes, FORMATS.items()):
        style(ax, "Correct passage in top 5 (%)" if ax is axes[0] else "")
        for i, (typ, _) in enumerate(groups):
            pair(ax, i, t_val("base", fmt, typ, "recall@5"),
                 [t_val(r, fmt, typ, "recall@5") for r in SEED_RUNS(fmt)], HUE[typ])
        ax.set_xticks(range(len(groups)))
        ax.set_xticklabels([g[1] for g in groups])
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    fig.suptitle("Fine-tuning lifts linked and twin questions; unlinked questions are not helped",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    key(fig)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    save(fig, out, "fig4_finetune_recall")
    plt.close(fig)

    # ---- Figure 5: training links vs held-out links ----
    cells = [("linked_fact_present", "train", "B", "Linked\nseen links\n(n = 63)"),
             ("linked_fact_present", "heldout", "B", "Linked\nheld-out\n(n = 24)"),
             ("linked_fact_absent", "train", "C", "Twin\nseen links\n(n = 33)"),
             ("linked_fact_absent", "heldout", "C", "Twin\nheld-out\n(n = 12)")]
    rows = [("recall@5", "Correct passage\nin top 5 (%)"),
            ("prefers_correct", "Right kind of passage\nranked higher (%)")]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), sharey=True)
    for r, (metric, ylabel) in enumerate(rows):
        for c, (fmt, title) in enumerate(FORMATS.items()):
            ax = axes[r][c]
            style(ax, ylabel if c == 0 else "")
            for i, (cell, split, typ, _) in enumerate(cells):
                pair(ax, i, c_val("base", fmt, cell, split, metric),
                     [c_val(run, fmt, cell, split, metric) for run in SEED_RUNS(fmt)], HUE[typ])
            ax.set_xticks(range(len(cells)))
            ax.set_xticklabels([x[3] for x in cells] if r == 1 else [""] * len(cells))
            if r == 0:
                ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    fig.suptitle("Seen links are learned completely; on held-out links only the choice between\n"
                 "guideline and generic passage carries over", fontsize=10.5, color=INK,
                 x=0.01, ha="left")
    key(fig)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    save(fig, out, "fig5_seen_vs_heldout")
    plt.close(fig)

    # ---- Figure 6: questions that name PCOS ----
    measures = [("recall@5", "Guideline passage\nin top 5"), ("generic@5", "General passage\nin top 5"),
                ("both@5", "Both\nin top 5")]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3), sharey=True)
    for ax, (fmt, title) in zip(axes, FORMATS.items()):
        style(ax, "Share of 24 named questions (%)" if ax is axes[0] else "")
        for i, (metric, _) in enumerate(measures):
            pair(ax, i, t_val("base", fmt, "N", metric),
                 [t_val(r, fmt, "N", metric) for r in SEED_RUNS(fmt)], HUE["N"])
        ax.set_xticks(range(len(measures)))
        ax.set_xticklabels([m[1] for m in measures])
        ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    fig.suptitle("Questions that name PCOS: more guideline passages, fewer general ones",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    key(fig)
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    save(fig, out, "fig6_named_questions")
    plt.close(fig)
    print("wrote figures/fig4_finetune_recall, fig5_seen_vs_heldout, fig6_named_questions (.png, .pdf)")


if __name__ == "__main__":
    main()
