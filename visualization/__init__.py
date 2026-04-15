"""visualization package — graph and chart plotting."""
from .plotter import (
    plot_interaction_graph,
    plot_relation_bipartite,
    plot_metric_radar,
    plot_model_comparison,
    save_dataset_images,
    plot_model_dashboard,   # backward-compat alias
    plot_full_dashboard,
)

__all__ = [
    "plot_interaction_graph",
    "plot_relation_bipartite",
    "plot_metric_radar",
    "plot_model_comparison",
    "save_dataset_images",
    "plot_model_dashboard",
    "plot_full_dashboard",
]