"""
visualization/plotter.py
========================
Plotting utilities for OCPN complexity analysis.

Public API
----------
  plot_interaction_graph(model, ...)
      Draw the object interaction graph for a single model.

  plot_relation_bipartite(model, ...)
      Draw the bipartite activity–object relation graph for a single model.

  plot_metric_radar(results, ...)
      Radar/spider chart of normalised core metrics (7-metric set).

  plot_model_comparison(results, ...)
      Side-by-side bar comparison of core metrics across multiple models.

  plot_model_dashboard(model, result, save_path, ...)
      2×2 dashboard for a SINGLE model:
        [0,0] interaction graph   [0,1] relation bipartite graph
        [1,0] metric radar        [1,1] bar chart

  plot_full_dashboard(models, results, save_path, ...)
      Multi-model summary dashboard (radar + bar + up to 2 interaction graphs).
      Use this for cross-model overview; use plot_model_dashboard for per-dataset images.

Per-dataset images
------------------
  Call save_dataset_images() once per dataset/model to produce THREE separate
  PNGs inside a dedicated subfolder under output_dir:

      output/<dataset_slug>/
          01_object_interaction_graph.png
          02_activity_object_relations.png
          03_metric_summary.png

  Example:
      for model, result in zip(models, results):
          save_dataset_images(model, result, output_dir="output")
"""

from __future__ import annotations
from typing import Optional
import math
import os

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
import numpy as np

from core.model import OCPNModel
from metrics.complexity import MetricResult

# ── Aesthetic constants ────────────────────────────────────────────────────
PALETTE = [
    "#4C72B0", "#DD8452", "#55A868", "#C44E52",
    "#8172B3", "#937860", "#DA8BC3", "#8C8C8C",
]
EDGE_COLOR  = "#AAAACC"
NODE_COLOR  = "#4C72B0"
BG_COLOR    = "#F8F9FA"
ACCENT      = "#C44E52"

# Core metric labels used across radar and bar charts
# (7-metric set: OTC/AORC/OID structural, SAR/AFO interaction, RE/OC distribution)
_CORE_RADAR_LABELS = ["OID", "SAR", "AFO", "OC (norm)", "RE (norm)"]
_CORE_BAR_KEYS     = ["oid", "sar", "afo", "composite"]
_CORE_BAR_LABELS   = ["OID", "SAR", "AFO", "Composite (norm)"]


# ═══════════════════════════════════════════════════════════════════════════
# 1. Object Interaction Graph  (per-model)
# ═══════════════════════════════════════════════════════════════════════════

def plot_interaction_graph(
    model: OCPNModel,
    ax: Optional[plt.Axes] = None,
    show: bool = True,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Draw the object interaction graph for a single OCPNModel.

    Nodes  = object types (sized by activity count)
    Edges  = two object types share ≥1 activity
    Edge labels = shared activity count

    Parameters
    ----------
    model     : OCPNModel
    ax        : Matplotlib Axes (creates new figure if None).
    show      : Call plt.show() when standalone.
    save_path : Save figure to this path (standalone only).
    """
    G = model.interaction_graph
    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(8, 6))
        fig.patch.set_facecolor(BG_COLOR)
    else:
        fig = ax.get_figure()

    ax.set_facecolor(BG_COLOR)

    if G.number_of_nodes() == 0:
        ax.text(0.5, 0.5, "No objects in model", ha="center", va="center",
                transform=ax.transAxes, fontsize=14, color="grey")
        ax.axis("off")
        return fig

    pos = nx.spring_layout(G, seed=42, k=2.5)

    # Node sizes proportional to activity participation
    node_sizes = [
        300 + 200 * len(model.object_to_activities[node])
        for node in G.nodes()
    ]

    # Node colours by degree
    degrees    = dict(G.degree())
    max_degree = max(degrees.values()) if degrees else 1
    cmap       = plt.cm.Blues
    node_colors = [
        cmap(0.35 + 0.55 * degrees[n] / max(max_degree, 1))
        for n in G.nodes()
    ]

    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_size=node_sizes,
        node_color=node_colors,
        edgecolors="#2C3E50",
        linewidths=1.5,
    )
    nx.draw_networkx_labels(
        G, pos, ax=ax,
        font_size=10, font_weight="bold", font_color="#1A1A2E",
    )

    edges  = list(G.edges(data=True))
    widths = [1 + 1.5 * d.get("weight", 1) for _, _, d in edges]
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        width=widths,
        edge_color=EDGE_COLOR,
        alpha=0.8,
    )

    edge_labels = {
        (u, v): f"×{d['weight']}"
        for u, v, d in edges
    }
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, ax=ax,
        font_size=8, font_color="#555555",
    )

    ax.set_title(
        f"Object Interaction Graph — {model.name}\n"
        f"Objects: {G.number_of_nodes()}  |  Interaction edges: {G.number_of_edges()}",
        fontsize=12, fontweight="bold", pad=12,
    )
    ax.axis("off")

    if save_path and standalone:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  ✓ Saved → {save_path}")
    if show and standalone:
        plt.tight_layout()
        plt.show()
    return fig


# ═══════════════════════════════════════════════════════════════════════════
# 2. Bipartite Activity–Object Relation Graph  (per-model)
# ═══════════════════════════════════════════════════════════════════════════

def plot_relation_bipartite(
    model: OCPNModel,
    ax: Optional[plt.Axes] = None,
    show: bool = True,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Draw the bipartite graph of activities and object types for a single model.

    Left column  = activities  (square nodes, orange)
    Right column = object types (circle nodes, blue)
    Edges        = (activity, object-type) relation in R

    This shows every declared relation for THIS dataset only.

    Parameters
    ----------
    model     : OCPNModel
    ax        : Matplotlib Axes (creates new figure if None).
    show      : Call plt.show() when standalone.
    save_path : Save figure to this path (standalone only).
    """
    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(9, max(6, len(model.activities) * 0.55 + 2)))
        fig.patch.set_facecolor(BG_COLOR)
    else:
        fig = ax.get_figure()

    ax.set_facecolor(BG_COLOR)

    acts = sorted(model.activities)
    objs = sorted(model.objects)

    if not acts or not objs:
        ax.text(0.5, 0.5, "No activities or objects to display",
                ha="center", va="center", transform=ax.transAxes,
                fontsize=13, color="grey")
        ax.axis("off")
        return fig

    # Build positions: activities on left (x=0), objects on right (x=1)
    pos: dict[str, tuple] = {}
    n_acts = len(acts)
    n_objs = len(objs)

    for i, a in enumerate(acts):
        pos[a] = (0.0, 1 - i / max(n_acts - 1, 1))
    for j, o in enumerate(objs):
        pos[o] = (1.0, 1 - j / max(n_objs - 1, 1))

    # Build networkx bipartite graph
    B = nx.Graph()
    B.add_nodes_from(acts, bipartite=0)
    B.add_nodes_from(objs, bipartite=1)
    for act, obj in model.relations:
        B.add_edge(act, obj)

    # Draw edges first (behind nodes)
    nx.draw_networkx_edges(
        B, pos, ax=ax,
        edge_color=EDGE_COLOR, alpha=0.6, width=1.2,
    )

    # Draw activity nodes (square-ish via scatter markers)
    act_xs = [pos[a][0] for a in acts]
    act_ys = [pos[a][1] for a in acts]
    ax.scatter(act_xs, act_ys, s=500, c="#DD8452", marker="s",
               zorder=3, edgecolors="#7B3F10", linewidths=1.2, label="Activity")

    # Draw object nodes
    obj_xs = [pos[o][0] for o in objs]
    obj_ys = [pos[o][1] for o in objs]
    ax.scatter(obj_xs, obj_ys, s=500, c="#4C72B0", marker="o",
               zorder=3, edgecolors="#1A2C5B", linewidths=1.2, label="Object type")

    # Labels — activities (right-aligned on left side)
    for a in acts:
        ax.text(pos[a][0] - 0.04, pos[a][1], a,
                ha="right", va="center", fontsize=9, fontweight="bold",
                color="#1A1A2E")

    # Labels — objects (left-aligned on right side)
    for o in objs:
        ax.text(pos[o][0] + 0.04, pos[o][1], o,
                ha="left", va="center", fontsize=9, fontweight="bold",
                color="#1A1A2E")

    # Column headers
    ax.text(0.0, 1.06, "Activities", ha="center", va="bottom",
            fontsize=10, fontweight="bold", color="#DD8452",
            transform=ax.transAxes)
    ax.text(1.0, 1.06, "Object Types", ha="center", va="bottom",
            fontsize=10, fontweight="bold", color="#4C72B0",
            transform=ax.transAxes)

    ax.set_xlim(-0.45, 1.45)
    ax.set_ylim(-0.12, 1.12)
    ax.axis("off")

    ax.legend(
        loc="lower center",
        ncol=2,
        fontsize=9,
        framealpha=0.8,
        bbox_to_anchor=(0.5, -0.08),
    )

    ax.set_title(
        f"Activity–Object Relations — {model.name}\n"
        f"Activities: {len(acts)}  |  Object types: {len(objs)}  |  Relations: {len(model.relations)}",
        fontsize=12, fontweight="bold", pad=14,
    )

    if save_path and standalone:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  ✓ Saved → {save_path}")
    if show and standalone:
        plt.tight_layout()
        plt.show()
    return fig


# ═══════════════════════════════════════════════════════════════════════════
# 3. Radar / Spider chart  (updated to 7-metric core set)
# ═══════════════════════════════════════════════════════════════════════════

def plot_metric_radar(
    results: list[MetricResult],
    ax: Optional[plt.Axes] = None,
    show: bool = True,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Radar chart comparing normalised core metrics across one or more models.

    Axes shown (all normalised 0–1):
      OID, SAR, AFO (÷ OTC), OC (÷ (OTC-1)), RE (÷ log2(OTC))

    OTC and AORC are omitted (raw counts — not comparable across models).

    Parameters
    ----------
    results   : list of MetricResult (one or more models)
    ax        : existing polar Axes or None
    show      : call plt.show()
    save_path : save figure here
    """
    labels = _CORE_RADAR_LABELS

    def _row(r: MetricResult) -> list[float]:
        otc_safe = max(r.otc, 1)
        afo_norm = r.afo / otc_safe
        oc_norm  = r.oc  / (otc_safe - 1) if otc_safe > 1 else 0.0
        re_max   = math.log2(otc_safe) if otc_safe > 1 else 1.0
        re_norm  = r.re / re_max if re_max > 0 else 0.0
        return [
            r.oid,
            r.sar,
            min(afo_norm, 1.0),
            min(oc_norm,  1.0),
            min(re_norm,  1.0),
        ]

    N = len(labels)
    angles = [n / float(N) * 2 * math.pi for n in range(N)]
    angles += angles[:1]  # close polygon

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(7, 7), subplot_kw={"polar": True})
        fig.patch.set_facecolor(BG_COLOR)
    else:
        fig = ax.get_figure()

    ax.set_facecolor(BG_COLOR)
    ax.set_theta_offset(math.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, 1)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, size=11, fontweight="bold")
    ax.yaxis.set_tick_params(labelsize=7)
    ax.set_yticks([0.2, 0.4, 0.6, 0.8, 1.0])
    ax.grid(color="grey", linestyle="--", alpha=0.4)

    for i, result in enumerate(results):
        values = _row(result)
        values += values[:1]
        color = PALETTE[i % len(PALETTE)]
        ax.plot(angles, values, linewidth=2, linestyle="solid",
                color=color, label=result.model_name)
        ax.fill(angles, values, alpha=0.15, color=color)

    ax.legend(
        loc="upper right",
        bbox_to_anchor=(1.35, 1.15),
        fontsize=9,
        framealpha=0.8,
    )
    ax.set_title("Core Metric Radar (Normalised)", fontsize=13,
                 fontweight="bold", pad=20)

    if save_path and standalone:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  ✓ Saved → {save_path}")
    if show and standalone:
        plt.tight_layout()
        plt.show()
    return fig


# ═══════════════════════════════════════════════════════════════════════════
# 4. Side-by-side bar comparison  (updated metric set)
# ═══════════════════════════════════════════════════════════════════════════

def plot_model_comparison(
    results: list[MetricResult],
    ax: Optional[plt.Axes] = None,
    show: bool = True,
    save_path: Optional[str] = None,
) -> plt.Figure:
    """
    Grouped bar chart comparing core metrics across multiple models.

    Displays: OID, SAR, AFO, Composite (normalised to max).

    Parameters
    ----------
    results   : list of MetricResult
    ax        : existing Axes or None
    show      : call plt.show()
    save_path : save figure here
    """
    metric_keys   = _CORE_BAR_KEYS
    metric_labels = _CORE_BAR_LABELS

    n_models  = len(results)
    n_metrics = len(metric_keys)
    x         = np.arange(n_metrics)
    width     = 0.8 / n_models

    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(10, 5))
        fig.patch.set_facecolor(BG_COLOR)
    else:
        fig = ax.get_figure()

    ax.set_facecolor(BG_COLOR)

    max_composite = max((r.composite for r in results), default=1) or 1

    for i, result in enumerate(results):
        values = []
        for k in metric_keys:
            v = getattr(result, k)
            if k == "composite":
                v = v / max_composite  # normalise for visual comparison
            values.append(v)

        offset = (i - n_models / 2 + 0.5) * width
        bars = ax.bar(
            x + offset, values, width,
            label=result.model_name,
            color=PALETTE[i % len(PALETTE)],
            alpha=0.85,
            edgecolor="white",
            linewidth=0.6,
        )
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.01,
                f"{val:.2f}",
                ha="center", va="bottom", fontsize=7.5, color="#333",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(metric_labels, fontsize=11)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Metric Value (Composite normalised to max)", fontsize=10)
    ax.set_title("Model Complexity Comparison", fontsize=13, fontweight="bold")
    ax.legend(fontsize=9, framealpha=0.8)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)

    if save_path and standalone:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  ✓ Saved → {save_path}")
    if show and standalone:
        plt.tight_layout()
        plt.show()
    return fig


# ═══════════════════════════════════════════════════════════════════════════
# 5. Per-dataset: three separate images in a dedicated subfolder
# ═══════════════════════════════════════════════════════════════════════════

def _slug(name: str) -> str:
    """Convert a dataset name to a safe directory/file name slug."""
    import re
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def save_dataset_images(
    model: OCPNModel,
    result: MetricResult,
    output_dir: str = "output",
    show: bool = False,
) -> str:
    """
    Save THREE separate PNG images for a single dataset into its own subfolder.

    Folder structure created:
        <output_dir>/<dataset_slug>/
            01_object_interaction_graph.png
            02_activity_object_relations.png
            03_metric_summary.png

    Parameters
    ----------
    model      : OCPNModel — the dataset's extracted model
    result     : MetricResult — pre-computed metrics for this model
    output_dir : root output directory (created if absent)
    show       : call plt.show() for each figure

    Returns
    -------
    str — path to the dataset subfolder
    """
    folder = os.path.join(output_dir, _slug(model.name))
    os.makedirs(folder, exist_ok=True)

    # 1. Object Interaction Graph
    p1 = os.path.join(folder, "01_object_interaction_graph.png")
    fig1, ax1 = plt.subplots(figsize=(10, 7))
    fig1.patch.set_facecolor(BG_COLOR)
    plot_interaction_graph(model, ax=ax1, show=False)
    plt.tight_layout()
    fig1.savefig(p1, dpi=150, bbox_inches="tight")
    plt.close(fig1)
    if show:
        plt.show()
    print(f"    ✓ {p1}")

    # 2. Activity–Object Bipartite Relation Graph
    p2 = os.path.join(folder, "02_activity_object_relations.png")
    n_acts = len(model.activities)
    fig_h  = max(7, n_acts * 0.55 + 2)
    fig2, ax2 = plt.subplots(figsize=(11, fig_h))
    fig2.patch.set_facecolor(BG_COLOR)
    plot_relation_bipartite(model, ax=ax2, show=False)
    plt.tight_layout()
    fig2.savefig(p2, dpi=150, bbox_inches="tight")
    plt.close(fig2)
    if show:
        plt.show()
    print(f"    ✓ {p2}")

    # 3. Metric Summary (table + complexity gauge)
    p3 = os.path.join(folder, "03_metric_summary.png")
    fig3 = plt.figure(figsize=(12, 9), facecolor=BG_COLOR)
    # Top strip: complexity gauge (30% of height)
    # Bottom area: metric table (70% of height)
    gs3 = fig3.add_gridspec(2, 1, height_ratios=[1, 2.2], hspace=0.08)
    ax_gauge = fig3.add_subplot(gs3[0])
    ax_table = fig3.add_subplot(gs3[1])
    _draw_complexity_gauge(ax_gauge, result)
    _draw_metric_table(ax_table, result)
    fig3.savefig(p3, dpi=150, bbox_inches="tight")
    plt.close(fig3)
    if show:
        plt.show()
    print(f"    ✓ {p3}")

    return folder


# ─────────────────────────────────────────────────────────────────────────
# Complexity score helpers
# ─────────────────────────────────────────────────────────────────────────

def _complexity_score(result: MetricResult) -> float:
    """
    Return a normalised complexity percentage (0.0 – 100.0).

    We derive this from the five bounded core metrics (all 0–1 range):
        OID, SAR, AFO_norm, OC_norm, RE_norm

    OTC and AORC are raw counts and excluded to keep the scale model-agnostic.
    Equal weight across the five normalised signals.
    """
    otc_safe = max(result.otc, 1)
    afo_norm = min(result.afo / otc_safe, 1.0)
    oc_norm  = min(result.oc  / (otc_safe - 1), 1.0) if otc_safe > 1 else 0.0
    re_max   = math.log2(otc_safe) if otc_safe > 1 else 1.0
    re_norm  = min(result.re / re_max, 1.0) if re_max > 0 else 0.0

    score = (result.oid + result.sar + afo_norm + oc_norm + re_norm) / 5.0
    return round(min(score * 100, 100.0), 1)


def _complexity_level(pct: float) -> tuple[str, str, str]:
    """
    Map a percentage to (label, hex_colour, description).

    Bands:
        0–25   → Low        green
        25–50  → Medium     amber
        50–75  → High       orange
        75–100 → Very High  red
    """
    if pct < 25:
        return "Low",       "#2ECC71", "Few cross-object dependencies"
    elif pct < 50:
        return "Medium",    "#F39C12", "Moderate inter-object coordination"
    elif pct < 75:
        return "High",      "#E67E22", "Dense cross-object interactions"
    else:
        return "Very High", "#E74C3C", "Highly coupled, many shared activities"


def _draw_complexity_gauge(ax: plt.Axes, result: MetricResult) -> None:
    """
    Draw a horizontal progress-bar style complexity gauge with:
      - coloured fill showing the percentage
      - four labelled band zones (Low / Medium / High / Very High)
      - a needle/marker at the exact score
      - percentage and level label displayed prominently
    """
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1)
    ax.axis("off")

    pct   = _complexity_score(result)
    level, color, desc = _complexity_level(pct)

    bar_y  = 0.30   # vertical centre of the bar
    bar_h  = 0.28   # bar height in axes units

    # ── Background track (full grey bar) ──────────────────────────────────
    ax.barh(bar_y, 100, height=bar_h, left=0,
            color="#E0E0E0", edgecolor="#CCCCCC", linewidth=0.8,
            align="center")

    # ── Zone fills (Low / Medium / High / Very High) ───────────────────────
    zones = [
        (0,  25,  "#2ECC71", "Low"),
        (25, 50,  "#F39C12", "Medium"),
        (50, 75,  "#E67E22", "High"),
        (75, 100, "#E74C3C", "Very High"),
    ]
    for x0, x1, zcolor, zlabel in zones:
        ax.barh(bar_y, x1 - x0, height=bar_h, left=x0,
                color=zcolor, alpha=0.18, align="center", edgecolor="none")
        ax.text((x0 + x1) / 2, bar_y - bar_h / 2 - 0.06,
                zlabel, ha="center", va="top", fontsize=8,
                color=zcolor, fontweight="bold")
        # Zone boundary ticks
        if x0 > 0:
            ax.plot([x0, x0],
                    [bar_y - bar_h / 2, bar_y + bar_h / 2],
                    color="#BBBBBB", lw=0.8, zorder=2)

    # ── Filled portion up to score ─────────────────────────────────────────
    ax.barh(bar_y, pct, height=bar_h, left=0,
            color=color, alpha=0.85, align="center",
            edgecolor="none", zorder=3)

    # ── Needle marker ──────────────────────────────────────────────────────
    ax.plot([pct, pct],
            [bar_y - bar_h / 2 - 0.04, bar_y + bar_h / 2 + 0.04],
            color="#2C3E50", lw=2.5, zorder=5)
    ax.plot(pct, bar_y + bar_h / 2 + 0.05,
            marker="v", color="#2C3E50", markersize=8, zorder=6)

    # ── Percentage text inside / beside bar ───────────────────────────────
    txt_x = min(pct + 1.5, 97)
    ax.text(txt_x, bar_y, f"{pct:.1f}%",
            va="center", ha="left", fontsize=14,
            fontweight="bold", color="#2C3E50", zorder=7)

    # ── Level badge ───────────────────────────────────────────────────────
    ax.text(50, bar_y + bar_h / 2 + 0.26,
            f"Complexity Level:  {level}",
            ha="center", va="bottom", fontsize=15, fontweight="bold",
            color=color)

    # ── Description subtitle ──────────────────────────────────────────────
    ax.text(50, bar_y + bar_h / 2 + 0.10,
            desc, ha="center", va="bottom", fontsize=9,
            color="#555555", style="italic")

    # ── Scale ticks (0, 25, 50, 75, 100) ─────────────────────────────────
    for tick in [0, 25, 50, 75, 100]:
        ax.text(tick, bar_y - bar_h / 2 - 0.18,
                f"{tick}%", ha="center", va="top",
                fontsize=7.5, color="#888888")

    ax.set_title(
        f"Metric Summary — {result.model_name}",
        fontsize=14, fontweight="bold", pad=10, color="#1A1A2E",
    )


def _draw_metric_table(ax: plt.Axes, result: MetricResult) -> None:
    """Render the metric table (without title — gauge carries it)."""
    ax.set_facecolor(BG_COLOR)
    ax.axis("off")

    pct   = _complexity_score(result)
    level, color, _ = _complexity_level(pct)

    rows_data = [
        # (section, label, value, unit)
        ("Structural",   "OTC  — Object-Type Count",      result.otc,       ""),
        ("Structural",   "AORC — Relation Count",          result.aorc,      ""),
        ("Structural",   "OID  — Interaction Density",     result.oid,       ""),
        ("Interaction",  "SAR  — Shared Activity Ratio",   result.sar,       ""),
        ("Interaction",  "AFO  — Activity Fan-Out",        result.afo,       ""),
        ("Distribution", "RE   — Relation Entropy",        result.re,        "bits"),
        ("Distribution", "OC   — Object Coupling",         result.oc,        ""),
        ("Composite",    f"C(G) — Composite  [{level}  {pct:.1f}%]",
                                                           result.composite, ""),
        ("Diagnostic",   "OII  — Isolation Index",         result.oii,       ""),
        ("Diagnostic",   "DIAM — Graph Diameter",          result.diam,      ""),
    ]

    section_colors = {
        "Structural":   "#E8F0FE",
        "Interaction":  "#FEF0E8",
        "Distribution": "#E8FEF0",
        "Composite":    "#FEE8F0",
        "Diagnostic":   "#F3F3F3",
    }

    col_labels = ["Category", "Metric", "Value"]
    table_data = []
    row_colors = []
    composite_row_idx = None

    for idx, (section, label, value, unit) in enumerate(rows_data):
        if isinstance(value, float):
            val_str = f"{value:.4f}" + (f"  {unit}" if unit else "")
        else:
            val_str = str(value)
        table_data.append([section, label, val_str])
        row_colors.append([section_colors.get(section, "#FFFFFF")] * 3)
        if section == "Composite":
            composite_row_idx = idx

    tbl = ax.table(
        cellText=table_data,
        colLabels=col_labels,
        cellColours=row_colors,
        loc="center",
        cellLoc="left",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(10)
    tbl.scale(1.0, 1.70)

    # Style header row
    for j in range(len(col_labels)):
        tbl[(0, j)].set_facecolor("#2C3E50")
        tbl[(0, j)].get_text().set_color("white")
        tbl[(0, j)].get_text().set_fontweight("bold")

    # Highlight composite row with the level colour
    if composite_row_idx is not None:
        tbl_row = composite_row_idx + 1   # +1 for header
        for j in range(len(col_labels)):
            cell = tbl[(tbl_row, j)]
            cell.set_facecolor(color)
            cell.get_text().set_color("white")
            cell.get_text().set_fontweight("bold")


# kept for backward compatibility — wraps save_dataset_images
def plot_model_dashboard(
    model: OCPNModel,
    result: MetricResult,
    save_path: Optional[str] = None,
    show: bool = True,
) -> None:
    """
    Backward-compatible wrapper.
    Calls save_dataset_images() using the directory of save_path (or 'output').
    """
    out_dir = os.path.dirname(save_path) if save_path else "output"
    save_dataset_images(model, result, output_dir=out_dir, show=show)


# ═══════════════════════════════════════════════════════════════════════════
# 6. Multi-model summary dashboard  (cross-model overview)
# ═══════════════════════════════════════════════════════════════════════════

def plot_full_dashboard(
    models: list[OCPNModel],
    results: list[MetricResult],
    save_path: Optional[str] = None,
    show: bool = True,
) -> plt.Figure:
    """
    Render a cross-model summary dashboard.

    Layout:
      [0,0] Interaction graph of models[0]
      [0,1] Interaction graph of models[1]  (or blank if < 2 models)
      [1,0] Radar chart across ALL models
      [1,1] Bar comparison across ALL models

    Use plot_model_dashboard() for per-dataset individual images.

    Parameters
    ----------
    models    : list of OCPNModel (first two shown in top row)
    results   : list of MetricResult (all used in radar + bar)
    save_path : optional file path to save
    show      : call plt.show()
    """
    fig = plt.figure(figsize=(16, 12), facecolor=BG_COLOR)
    fig.suptitle(
        "OCPN Complexity Analysis — Multi-Model Overview",
        fontsize=16, fontweight="bold", y=0.98, color="#1A1A2E",
    )

    gs = fig.add_gridspec(2, 2, hspace=0.38, wspace=0.3)

    ax_g1    = fig.add_subplot(gs[0, 0])
    ax_g2    = fig.add_subplot(gs[0, 1])
    ax_radar = fig.add_subplot(gs[1, 0], polar=True)
    ax_bar   = fig.add_subplot(gs[1, 1])

    # Top-left: first model interaction graph
    plot_interaction_graph(models[0], ax=ax_g1, show=False)

    # Top-right: second model (or placeholder)
    if len(models) >= 2:
        plot_interaction_graph(models[1], ax=ax_g2, show=False)
    else:
        ax_g2.set_facecolor(BG_COLOR)
        ax_g2.text(0.5, 0.5, "Only one model\nprovided",
                   ha="center", va="center", transform=ax_g2.transAxes,
                   fontsize=13, color="grey")
        ax_g2.axis("off")

    # Bottom-left: radar (all models)
    plot_metric_radar(results, ax=ax_radar, show=False)

    # Bottom-right: bar comparison (all models)
    plot_model_comparison(results, ax=ax_bar, show=False)

    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
        print(f"  ✓ Multi-model dashboard saved → {save_path}")
    if show:
        plt.show()
    return fig