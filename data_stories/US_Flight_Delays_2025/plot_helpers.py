"""
plot_helpers.py: reusable charts for the US Flight Delays 2025 notebooks (01-05).

Every notebook cell does the SQL work in DuckDB and passes the small result
DataFrame to ONE function from this file. The notebooks stay about SQL; the
matplotlib details live here.

Usage (inside a notebook cell):
    import plot_helpers as ph
    ph.bar(df, "Month", "flights", title="Flights per Month")

Every function returns a matplotlib Figure. Put it last in a cell (or inside
mo.hstack / mo.vstack) and marimo draws it. Figures are built with
matplotlib.figure.Figure, not pyplot, so no figure is left open between runs.
"""

import matplotlib
import matplotlib.colors
import matplotlib.ticker
from matplotlib.figure import Figure

# Show "$" as a plain dollar sign (no math formulas in labels).
matplotlib.rcParams["text.parse_math"] = False

# One fixed color order for categories (series 1, 2, 3, ...), never cycled.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
          "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
GOOD = "#2a78d6"     # better than the benchmark (blue)
BAD = "#eb6834"      # worse than the benchmark (orange)
MUTED = "#8a8985"    # neutral marks (reference lines, connectors)
SEQUENTIAL = "Blues"  # one hue, light -> dark, for magnitudes (heatmaps)


# ─────────────────────────────────────────────
# Shared styling
# ─────────────────────────────────────────────
def _new(figsize):
    fig = Figure(figsize=figsize, layout="constrained")
    return fig, fig.subplots()


def _lbl(given, fallback):
    """Use the given axis label; None means "use the column name", "" means no label."""
    return fallback if given is None else given


def _finish(ax, title, xlabel, ylabel, grid_axis="y"):
    ax.set_title(title, fontsize=12, fontweight="bold", loc="left")
    ax.set_xlabel(xlabel or "")
    ax.set_ylabel(ylabel or "")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, alpha=0.25)
        ax.set_axisbelow(True)


def _number(v, _=None):
    return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:g}"


def _thousands(ax, axis="y"):
    """1,250,000 instead of 1.25e6; small values (e.g. 0.35%) keep their decimals."""
    fmt = matplotlib.ticker.FuncFormatter(_number)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


# ─────────────────────────────────────────────
# Bars
# ─────────────────────────────────────────────
def bar(df, x, y, title="", xlabel=None, ylabel=None, color=SERIES[0],
        rotation=0, figsize=(7, 3.6)):
    """Vertical bars in the DataFrame's row order (sort in SQL)."""
    fig, ax = _new(figsize)
    ax.bar(df[x].astype(str), df[y], color=color, width=0.7)
    ax.tick_params(axis="x", rotation=rotation)
    _thousands(ax)
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, y))
    return fig


def hbar(df, label, value, title="", xlabel=None, ylabel=None, color=SERIES[0],
         figsize=(7, 4.2)):
    """Horizontal bars; the first row of df is drawn at the top."""
    fig, ax = _new(figsize)
    ax.barh(df[label].astype(str), df[value], color=color, height=0.7)
    ax.invert_yaxis()
    _thousands(ax, "x")
    _finish(ax, title, _lbl(xlabel, value), _lbl(ylabel, label), grid_axis="x")
    return fig


def hbar_vs_zero(df, label, value, title="", xlabel=None, ylabel=None,
                 figsize=(7, 4.2)):
    """Horizontal bars around 0: blue = below 0 (better), orange = above 0 (worse)."""
    fig, ax = _new(figsize)
    colors = [GOOD if v <= 0 else BAD for v in df[value]]
    ax.barh(df[label].astype(str), df[value], color=colors, height=0.7)
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.invert_yaxis()
    _finish(ax, title, _lbl(xlabel, value), _lbl(ylabel, label), grid_axis="x")
    return fig


def bar_vs_zero(df, x, y, title="", xlabel=None, ylabel=None, rotation=0,
                figsize=(7, 3.6)):
    """Vertical bars around 0: blue = below 0 (better), orange = above 0 (worse)."""
    fig, ax = _new(figsize)
    colors = [GOOD if v <= 0 else BAD for v in df[y]]
    ax.bar(df[x].astype(str), df[y], color=colors, width=0.7)
    ax.axhline(0, color=MUTED, linewidth=1)
    ax.tick_params(axis="x", rotation=rotation)
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, y))
    return fig


def grouped_bar(df, x, y_cols, labels=None, title="", xlabel=None, ylabel=None,
                rotation=0, figsize=(8, 3.8)):
    """Side-by-side bars: one group per row of df, one bar per column in y_cols."""
    labels = labels or y_cols
    fig, ax = _new(figsize)
    n = len(y_cols)
    width = 0.8 / n
    positions = range(len(df))
    for i, (col, lab) in enumerate(zip(y_cols, labels)):
        ax.bar([p + (i - (n - 1) / 2) * width for p in positions], df[col],
               width=width * 0.92, color=SERIES[i], label=lab)
    ax.set_xticks(list(positions), df[x].astype(str), rotation=rotation)
    ax.legend(frameon=False)
    _finish(ax, title, _lbl(xlabel, x), ylabel)
    return fig


def stacked_bar(df_long, x, group, value, title="", xlabel=None, ylabel=None,
                share=False, group_order=None, rotation=0, figsize=(8, 3.8)):
    """Stacked bars from a long table (one row per x and group).

    share=True stacks percentages (every bar adds up to 100%).
    """
    wide = df_long.pivot_table(index=x, columns=group, values=value,
                               aggfunc="sum", fill_value=0, sort=False)
    if group_order:
        wide = wide[[g for g in group_order if g in wide.columns]]
    if share:
        wide = wide.div(wide.sum(axis=1), axis=0) * 100
    fig, ax = _new(figsize)
    bottom = [0] * len(wide)
    labels = [str(i) for i in wide.index]
    for i, col in enumerate(wide.columns):
        ax.bar(labels, wide[col], bottom=bottom, color=SERIES[i % len(SERIES)],
               label=str(col), width=0.7, edgecolor="white", linewidth=1)
        bottom = [b + v for b, v in zip(bottom, wide[col])]
    ax.tick_params(axis="x", rotation=rotation)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
    if not share:
        _thousands(ax)
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, ("Share (%)" if share else value)))
    return fig


def stacked_bar_wide(df, x, y_cols, labels=None, **kwargs):
    """stacked_bar for a wide table: one column per stack segment (y_cols)."""
    labels = labels or y_cols
    long = df.melt(id_vars=[x], value_vars=y_cols, var_name="segment",
                   value_name="value")
    long["segment"] = long["segment"].map(dict(zip(y_cols, labels)))
    return stacked_bar(long, x, "segment", "value", group_order=labels, **kwargs)


# ─────────────────────────────────────────────
# Lines
# ─────────────────────────────────────────────
def line(df, x, y, title="", xlabel=None, ylabel=None, markers=True,
         from_zero=False, color=SERIES[0], figsize=(7, 3.6)):
    """One line. Dates on x are fine (pandas datetime or DATE)."""
    fig, ax = _new(figsize)
    ax.plot(df[x], df[y], color=color, linewidth=2,
            marker="o" if markers else None, markersize=5)
    if from_zero:
        ax.set_ylim(bottom=0)
    if markers and len(df) <= 31:
        ax.set_xticks(list(df[x]))
    _thousands(ax)
    if not markers:
        fig.autofmt_xdate()
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, y))
    return fig


def two_lines(df, x, y_light, y_bold, label_light, label_bold, title="",
              xlabel=None, ylabel=None, figsize=(9, 3.6)):
    """A thin gray raw series with a bold smoothed series on top (same unit)."""
    fig, ax = _new(figsize)
    ax.plot(df[x], df[y_light], color=MUTED, linewidth=1, alpha=0.7,
            label=label_light)
    ax.plot(df[x], df[y_bold], color=SERIES[0], linewidth=2, label=label_bold)
    ax.legend(frameon=False)
    fig.autofmt_xdate()
    _finish(ax, title, _lbl(xlabel, x), ylabel)
    return fig


def multi_line(df_long, x, group, y, title="", xlabel=None, ylabel=None,
               figsize=(8, 3.8)):
    """One line per group from a long table (at most 8 groups)."""
    fig, ax = _new(figsize)
    for i, (name, part) in enumerate(df_long.groupby(group, sort=False)):
        ax.plot(part[x], part[y], color=SERIES[i % len(SERIES)], linewidth=2,
                marker="o", markersize=4, label=str(name))
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, y))
    return fig


def cumulative_share(df, label, cum_pct, title="", xlabel=None, ylabel=None,
                     figsize=(8, 3.6)):
    """Pareto curve: cumulative % by rank, with an 80% reference line."""
    fig, ax = _new(figsize)
    ax.plot(df[label].astype(str), df[cum_pct], color=SERIES[0], linewidth=2,
            marker="o", markersize=6)
    ax.axhline(80, color=MUTED, linewidth=1, linestyle="--")
    ax.text(len(df) - 1, 81, "80%", color=MUTED, ha="right", va="bottom",
            fontsize=8)
    ax.set_ylim(0, 105)
    _finish(ax, title, _lbl(xlabel, label), _lbl(ylabel, cum_pct))
    return fig


# ─────────────────────────────────────────────
# Points, ranges, grids
# ─────────────────────────────────────────────
def bubble(df, x, y, size, label, title="", xlabel=None, ylabel=None,
           figsize=(7, 4.4)):
    """Labeled bubbles: position = two rates, area = volume."""
    fig, ax = _new(figsize)
    biggest = df[size].max()
    areas = 60 + 1400 * df[size] / biggest
    ax.scatter(df[x], df[y], s=areas, color=SERIES[0], alpha=0.55,
               edgecolor="white", linewidth=1.5)
    for _, row in df.iterrows():
        ax.annotate(str(row[label]), (row[x], row[y]), fontsize=8,
                    ha="center", va="center")
    _finish(ax, title, _lbl(xlabel, x), _lbl(ylabel, y), grid_axis="both")
    return fig


def quantile_ranges(df, label, p25, p50, p75, p90, title="", xlabel=None,
                    figsize=(7, 4.4)):
    """One row per label: P25-P75 box, median tick, whisker to P90."""
    fig, ax = _new(figsize)
    ys = range(len(df))
    names = df[label].astype(str)
    ax.hlines(ys, df[p75], df[p90], color=MUTED, linewidth=1.5)
    ax.barh(ys, df[p75] - df[p25], left=df[p25], height=0.55,
            color=SERIES[0], alpha=0.45, label="P25 to P75")
    ax.scatter(df[p50], ys, marker="|", s=220, color=SERIES[0],
               linewidth=2.5, label="Median (P50)")
    ax.scatter(df[p90], ys, s=30, color=BAD, zorder=3, label="P90")
    ax.axvline(0, color=MUTED, linewidth=1)
    ax.set_yticks(list(ys), names)
    ax.invert_yaxis()
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    _finish(ax, title, xlabel, label, grid_axis="x")
    return fig


def dumbbell(df, x, y_start, y_end, label_start, label_end, title="",
             xlabel=None, ylabel=None, rotation=0, figsize=(8, 3.8)):
    """Two values per category joined by a line (e.g. departure vs arrival delay)."""
    fig, ax = _new(figsize)
    xs = df[x].astype(str)
    ax.vlines(xs, df[y_start], df[y_end], color=MUTED, linewidth=2)
    ax.scatter(xs, df[y_start], s=70, color=SERIES[1], zorder=3, label=label_start)
    ax.scatter(xs, df[y_end], s=70, color=SERIES[0], zorder=3, label=label_end)
    ax.tick_params(axis="x", rotation=rotation)
    ax.legend(frameon=False)
    _finish(ax, title, _lbl(xlabel, x), ylabel)
    return fig


def heatmap(df_long, row, col, value, title="", xlabel=None, ylabel=None,
            row_labels=None, cbar_label=None, cmap=SEQUENTIAL, log=False,
            rows_up=False, figsize=(9, 3.8)):
    """Grid of colored cells from a long table (one row per row/col pair).

    row_labels: optional dict to rename the row keys (e.g. 1 -> "Mon").
    log=True uses a log color scale (for counts that span many orders).
    rows_up=True puts the smallest row value at the bottom (like a y axis).
    """
    grid = df_long.pivot_table(index=row, columns=col, values=value,
                               aggfunc="mean")
    fig, ax = _new(figsize)
    norm = None
    if log:
        norm = matplotlib.colors.LogNorm(vmin=max(grid.min().min(), 1),
                                         vmax=grid.max().max())
    image = ax.imshow(grid.values, aspect="auto", cmap=cmap, norm=norm)
    ax.set_xticks(range(len(grid.columns)), [str(c) for c in grid.columns],
                  fontsize=8)
    names = [row_labels.get(r, r) if row_labels else r for r in grid.index]
    ax.set_yticks(range(len(grid.index)), [str(n) for n in names], fontsize=8)
    if rows_up:
        ax.invert_yaxis()
    cbar = fig.colorbar(image, ax=ax, label=_lbl(cbar_label, value), shrink=0.9)
    if log:
        # plain numbers (1,000) instead of 10^3, which needs math text
        cbar.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(_number))
    _finish(ax, title, _lbl(xlabel, col), _lbl(ylabel, row), grid_axis=None)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    return fig


def null_profile(df, column, null_pct, title="", figsize=(8, 7)):
    """Missing values per column (from DuckDB SUMMARIZE), most missing on top."""
    ordered = df.sort_values([null_pct, column], ascending=[False, True])
    fig, ax = _new(figsize)
    ax.barh(ordered[column], ordered[null_pct], color=SERIES[0], height=0.7)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.tick_params(axis="y", labelsize=8)
    _finish(ax, title, "NULL values (%)", "", grid_axis="x")
    return fig
