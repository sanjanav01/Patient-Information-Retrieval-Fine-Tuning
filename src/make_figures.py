"""Draw the paper figures from the evaluation summary CSVs.

Reads   results/<name>.csv files written by src.evaluate (condition, type, metrics, n)
Writes  figures/fig1_baseline_recall.{png,pdf}
        figures/fig2_baseline_preference.{png,pdf}
        figures/fig3_keyword_vs_embedding.{png,pdf}

Usage:
    python -m src.make_figures
    python -m src.make_figures --dense results/baseline_dense.csv --bm25 results/pilot_bm25.csv
"""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Categorical colours, fixed by item type (never by position). Hatching repeats the
# identity so the figures survive greyscale printing.
TYPES = {
    "B": ("Linked topic, linking fact present", "#2a78d6", ""),
    "C": ("Linked topic, twin record (no PCOS)", "#eb6834", "///"),
    "A": ("Unlinked topic", "#1baf7a", "..."),
}
CONDITIONS = {
    "q": "Question\nonly",
    "raw": "Raw\nrecord",
    "summary": "Summary",
    "selected": "Selected\nfacts",
    "oracle": "Linking facts\n(upper bound)",
}
INK, MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
N_PREFERENCE = 45   # items of each type that have both a guideline and a generic passage


def wilson(p, n, z=1.96):
    """95% Wilson score interval for a proportion, as (lower error, upper error)."""
    if n == 0:
        return 0.0, 0.0
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    return max(0.0, p - (centre - half)), max(0.0, (centre + half) - p)


def style(ax, ylabel):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_ylim(0, 112)
    ax.set_yticks(range(0, 101, 20))
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.tick_params(axis="both", colors=MUTED, length=0, labelsize=8.5)


def grouped_bars(ax, df, metric, types, conditions, n_override=None, width=None):
    width = width or 0.8 / len(types)
    for j, t in enumerate(types):
        label, colour, hatch = TYPES[t]
        for i, cond in enumerate(conditions):
            row = df[(df.condition == cond) & (df.type == t)]
            if row.empty or pd.isna(row[metric].iloc[0]):
                continue
            p = float(row[metric].iloc[0])
            n = n_override or int(row["n"].iloc[0])
            lo, hi = wilson(p, n)
            x = i + (j - (len(types) - 1) / 2) * width
            ax.bar(x, p * 100, width * 0.9, color=colour, hatch=hatch, edgecolor=SURFACE,
                   linewidth=0.8, label=label if i == 0 else None, zorder=2)
            ax.errorbar(x, p * 100, yerr=[[lo * 100], [hi * 100]], color=INK, linewidth=0.8,
                        capsize=2, zorder=3)
            ax.text(x, min(p + hi, 1.0) * 100 + 1.5, f"{p * 100:.0f}", ha="center", va="bottom",
                    fontsize=7.5, color=INK)
    ax.set_xticks(range(len(conditions)))
    ax.set_xticklabels([CONDITIONS[c] for c in conditions])


def legend(fig, ax, ncol):
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=ncol, frameon=False, fontsize=8.5,
               handlelength=1.6, columnspacing=1.6)


def save(fig, out_dir, name):
    for ext in ("png", "pdf"):
        fig.savefig(out_dir / f"{name}.{ext}", dpi=300, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"  {out_dir / name}.png / .pdf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dense", default="results/baseline_dense.csv")
    ap.add_argument("--bm25", default="results/pilot_bm25.csv")
    ap.add_argument("--dense-name", default="Qwen3-Embedding-0.6B (no fine-tuning)")
    ap.add_argument("--out", default="figures")
    args = ap.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    dense, bm25 = pd.read_csv(args.dense), pd.read_csv(args.bm25)
    conds = list(CONDITIONS)

    # Figure 1: recall@5 by record format and item type
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    grouped_bars(ax, dense, "recall@5", ["B", "C", "A"], conds)
    style(ax, "Correct passage in top 5 (%)")
    ax.set_title(f"Baseline retrieval by record format: {args.dense_name}", fontsize=10,
                 color=INK, loc="left", pad=10)
    legend(fig, ax, 3)
    fig.subplots_adjust(bottom=0.22)
    save(fig, out_dir, "fig1_baseline_recall")

    # Figure 2: does the model prefer the right kind of passage?
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    grouped_bars(ax, dense, "prefers_correct", ["B", "C"], conds, n_override=N_PREFERENCE)
    ax.axhline(50, color=MUTED, linewidth=0.8, linestyle=(0, (4, 3)), zorder=1)
    ax.set_xlim(-0.6, len(conds) - 0.4)
    ax.text(len(conds) - 0.36, 50, "no\npreference", fontsize=7.5, color=MUTED, ha="left",
            va="center", clip_on=False)
    style(ax, "Correct passage ranked above\nthe contrasting one (%)")
    ax.set_title("Baseline: guideline vs generic passage, same question, record differs by one fact",
                 fontsize=10, color=INK, loc="left", pad=10)
    legend(fig, ax, 2)
    fig.subplots_adjust(bottom=0.22)
    save(fig, out_dir, "fig2_baseline_preference")

    # Figure 3: keyword search vs embedding model, question only vs raw record
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)
    for ax, (df, name) in zip(axes, ((bm25, "Keyword search (BM25)"), (dense, "Embedding model (Qwen3 0.6B)"))):
        grouped_bars(ax, df, "recall@5", ["B", "C", "A"], ["q", "raw"])
        style(ax, "Correct passage in top 5 (%)" if ax is axes[0] else "")
        ax.set_title(name, fontsize=9.5, color=INK, loc="left", pad=8)
    legend(fig, axes[0], 3)
    fig.subplots_adjust(bottom=0.24, wspace=0.08)
    save(fig, out_dir, "fig3_keyword_vs_embedding")


if __name__ == "__main__":
    main()
