"""
metrics/complexity.py
=====================
Implements all complexity metrics for an OCPNModel.

Core metrics (7 — used in composite C(G))
------------------------------------------
A) Structural
   OTC  — Object-Type Count
   AORC — Activity–Object Relation Count
   OID  — Object Interaction Density

B) Interaction-based
   SAR  — Shared Activity Ratio
   AFO  — Activity Fan-Out

C) Distribution-aware
   RE   — Relation Entropy  (Shannon entropy over activity–object distribution)
   OC   — Object Coupling   (avg degree in interaction graph)

D) Composite
   C(G) — weighted linear combination of all 7 above

Diagnostic / optional metrics (computed but NOT part of composite)
-------------------------------------------------------------------
   OII  — Object Isolation Index
   DIAM — Interaction Graph Diameter

Note on SD (Synchronization Degree)
------------------------------------
SD was removed from the core set because its formula is identical to SAR:
    SD = SAR = |{a ∈ A : |objects(a)| > 1}| / |A|
Keeping both would double-count the same signal in the composite score.
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Optional

import networkx as nx

from core.model import OCPNModel


# ═══════════════════════════════════════════════════════════════════════════
# Result container
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class MetricResult:
    """
    Holds all computed metric values for one OCPNModel.

    Core metrics (contribute to composite C(G)):
        otc, aorc, oid, sar, afo, re, oc

    Diagnostic metrics (informational only):
        oii, diam
    """
    model_name: str

    # ── Core metrics (composite inputs) ───────────────────────────────────
    otc:  float = 0.0   # Object-Type Count
    aorc: float = 0.0   # Activity–Object Relation Count
    oid:  float = 0.0   # Object Interaction Density
    sar:  float = 0.0   # Shared Activity Ratio
    afo:  float = 0.0   # Activity Fan-Out
    re:   float = 0.0   # Relation Entropy
    oc:   float = 0.0   # Object Coupling
    composite: float = 0.0  # C(G)

    # ── Diagnostic metrics ─────────────────────────────────────────────────
    oii:  float = 0.0   # Object Isolation Index
    diam: float = 0.0   # Interaction Graph Diameter

    # ── Weights used for composite ────────────────────────────────────────
    weights: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        """Return all metrics as a plain dictionary (useful for DataFrames)."""
        return {
            "Model":                         self.model_name,
            # Core
            "OTC  – Object-Type Count":      self.otc,
            "AORC – Relation Count":         self.aorc,
            "OID  – Interaction Density":    self.oid,
            "SAR  – Shared Activity Ratio":  self.sar,
            "AFO  – Activity Fan-Out":       self.afo,
            "RE   – Relation Entropy":       self.re,
            "OC   – Object Coupling":        self.oc,
            "C(G) – Composite Complexity":   self.composite,
            # Diagnostic
            "OII  – Object Isolation Index": self.oii,
            "DIAM – Graph Diameter":         self.diam,
        }


# ═══════════════════════════════════════════════════════════════════════════
# Metric computation class
# ═══════════════════════════════════════════════════════════════════════════

class ComplexityMetrics:
    """
    Computes structural, interaction-aware, and distribution-aware complexity
    metrics for an OCPNModel.

    Usage
    -----
    >>> cm = ComplexityMetrics(model)
    >>> result = cm.compute_all()
    >>> cm.print_report(result)

    Parameters
    ----------
    model : OCPNModel
        The OCPN to evaluate.
    weights : dict, optional
        Custom weights for composite complexity.
        Keys: 'w_otc', 'w_aorc', 'w_oid', 'w_sar', 'w_afo', 'w_re', 'w_oc'
        All default to 1/7 ≈ 0.1429 (equal weighting across 7 core metrics).
    """

    _W = round(1 / 7, 6)  # equal weight for each of 7 metrics

    DEFAULT_WEIGHTS = {
        "w_otc":  _W,
        "w_aorc": _W,
        "w_oid":  _W,
        "w_sar":  _W,
        "w_afo":  _W,
        "w_re":   _W,
        "w_oc":   _W,
    }

    def __init__(
        self,
        model: OCPNModel,
        weights: Optional[dict] = None,
    ) -> None:
        self.model = model
        self.weights = {**self.DEFAULT_WEIGHTS, **(weights or {})}

    # ─────────────────────────────────────────────────────────────────────
    # A) Structural metrics
    # ─────────────────────────────────────────────────────────────────────

    def object_type_count(self) -> int:
        """
        OTC — Object-Type Count
        =======================
        Formula : OTC = |O|
        Meaning : Raw count of distinct object types in the model.
                  A higher OTC suggests a more heterogeneous process
                  involving more real-world entity categories.
        """
        return len(self.model.objects)

    def activity_object_relation_count(self) -> int:
        """
        AORC — Activity–Object Relation Count
        ======================================
        Formula : AORC = |R|
        Meaning : Total number of (activity, object-type) pairs.
                  Reflects the overall density of bindings between
                  process steps and data objects.
        """
        return len(self.model.relations)

    def object_interaction_density(self) -> float:
        """
        OID — Object Interaction Density
        =================================
        Formula : OID = |E_interaction| / (|O| * (|O|-1) / 2)
                  where E_interaction = edges in the object interaction graph.

        Meaning : Proportion of possible object-type pairs that actually
                  co-occur in at least one activity.
                  OID = 0  → no object types ever share an activity.
                  OID = 1  → every pair of object types shares an activity.

        Returns 0.0 for models with fewer than 2 object types.
        """
        n = len(self.model.objects)
        if n < 2:
            return 0.0
        max_edges = n * (n - 1) / 2
        actual_edges = self.model.interaction_graph.number_of_edges()
        return round(actual_edges / max_edges, 4)

    # ─────────────────────────────────────────────────────────────────────
    # B) Interaction-based metrics
    # ─────────────────────────────────────────────────────────────────────

    def shared_activity_ratio(self) -> float:
        """
        SAR — Shared Activity Ratio
        ============================
        Formula : SAR = |{a ∈ A : |objects(a)| > 1}| / |A|

        Meaning : Fraction of activities that touch more than one object type.
                  High SAR → many cross-object interactions → higher coordination
                  overhead and potential for synchronisation conflicts.

        Returns 0.0 if the activity set is empty.

        Note: SD (Synchronization Degree) has been removed from the core set
        because it is mathematically identical to SAR. Using both would
        double-count the same signal in the composite.
        """
        if not self.model.activities:
            return 0.0
        shared_count = sum(
            1
            for objs in self.model.activity_to_objects.values()
            if len(objs) > 1
        )
        return round(shared_count / len(self.model.activities), 4)

    def activity_fan_out(self) -> float:
        """
        AFO — Activity Fan-Out
        ======================
        Formula : AFO = (Σ_{a ∈ A} |objects(a)|) / |A|

        Meaning : Average number of object types each activity touches.
                  A high AFO signals that individual process steps are
                  heavily loaded with cross-object responsibilities.
                  Complements SAR: SAR tells you *how many* activities are
                  shared; AFO tells you *how deeply* each activity is shared.

        Returns 0.0 if no activities exist.
        """
        if not self.model.activities:
            return 0.0
        total = sum(len(objs) for objs in self.model.activity_to_objects.values())
        return round(total / len(self.model.activities), 4)

    # ─────────────────────────────────────────────────────────────────────
    # C) Distribution-aware metrics (new core additions)
    # ─────────────────────────────────────────────────────────────────────

    def relation_entropy(self) -> float:
        """
        RE — Relation Entropy
        ======================
        Formula : RE = -Σ p(o) · log2(p(o))
                  where p(o) = |activities involving o| / |R|

        Meaning : Shannon entropy over the distribution of relations across
                  object types.  Maximum entropy (uniform distribution)
                  indicates a balanced model where no single object type
                  dominates the relational structure.  Low entropy reveals
                  structural skew — one or two objects drive most of the
                  process complexity.

                  Unlike OTC and AORC (raw counts), RE captures *imbalance*:
                  two models with the same AORC can have very different RE if
                  one concentrates relations on a single object type.

        Returns 0.0 if no relations exist.
        """
        if not self.model.relations:
            return 0.0
        total_relations = len(self.model.relations)
        entropy = 0.0
        for obj in self.model.objects:
            count = len(self.model.object_to_activities[obj])
            if count > 0:
                p = count / total_relations
                entropy -= p * math.log2(p)
        return round(entropy, 4)

    def object_coupling(self) -> float:
        """
        OC — Object Coupling
        ====================
        Formula : OC = (2 · |E|) / |O|   (= average degree in interaction graph)

        Meaning : Average number of other object types each object type is
                  directly connected to through shared activities.
                  High OC → tightly coupled object types → harder to isolate
                  or evolve one object type independently.

                  Complements OID: OID is a global graph-density ratio;
                  OC is a per-node average that is sensitive to skew
                  (a star-topology graph has low OID but high OC at the hub).

        Returns 0.0 for models with no objects.
        """
        G = self.model.interaction_graph
        if len(G.nodes) == 0:
            return 0.0
        degrees = [d for _, d in G.degree()]
        return round(sum(degrees) / len(degrees), 4)

    # ─────────────────────────────────────────────────────────────────────
    # D) Composite complexity  (7-metric weighted combination)
    # ─────────────────────────────────────────────────────────────────────

    def composite_complexity(
        self,
        otc:  float,
        aorc: float,
        oid:  float,
        sar:  float,
        afo:  float,
        re:   float,
        oc:   float,
    ) -> float:
        """
        C(G) — Composite Complexity Score
        ===================================
        Formula : C(G) = w1·OTC + w2·AORC + w3·OID + w4·SAR
                        + w5·AFO + w6·RE   + w7·OC

        The 7 core metrics span three dimensions of OCPN complexity:
          Structural   : OTC, AORC, OID
          Interaction  : SAR, AFO
          Distribution : RE,  OC

        Note: OTC, AORC, AFO, OC, and RE are raw or unbounded values.
              Normalise them before computing the composite when comparing
              models of very different sizes.

        Parameters
        ----------
        otc, aorc, oid, sar, afo, re, oc : float
            Pre-computed metric values.
        """
        w = self.weights
        score = (
            w["w_otc"]  * otc
            + w["w_aorc"] * aorc
            + w["w_oid"]  * oid
            + w["w_sar"]  * sar
            + w["w_afo"]  * afo
            + w["w_re"]   * re
            + w["w_oc"]   * oc
        )
        return round(score, 4)

    # ─────────────────────────────────────────────────────────────────────
    # E) Diagnostic / optional metrics
    # ─────────────────────────────────────────────────────────────────────

    def object_isolation_index(self) -> float:
        """
        OII — Object Isolation Index  [diagnostic]
        ==============================
        Formula : OII = |{o ∈ O : o appears in no relation}| / |O|

        Meaning : Proportion of declared object types that are never
                  referenced by any activity.  OII > 0 often indicates
                  modelling gaps — objects declared but not yet integrated
                  into the process.  Useful as a quality-assurance check
                  rather than a complexity signal.

        Returns 0.0 if no objects are declared.
        """
        if not self.model.objects:
            return 0.0
        isolated = sum(
            1
            for o in self.model.objects
            if len(self.model.object_to_activities[o]) == 0
        )
        return round(isolated / len(self.model.objects), 4)

    def interaction_graph_diameter(self) -> float:
        """
        DIAM — Interaction Graph Diameter  [diagnostic]
        ===================================
        Formula : diameter of the object interaction graph
                  (longest shortest path between any two nodes).

        Meaning : Structural spread of the interaction network.
                  A large diameter indicates that some object types are
                  far apart in the process, requiring many intermediary
                  activities to bridge them.  Computed on the largest
                  connected component when the graph is disconnected.

        Returns 0.0 if the graph has fewer than 2 nodes.
        """
        G = self.model.interaction_graph
        if G.number_of_nodes() < 2:
            return 0.0
        if not nx.is_connected(G):
            largest = max(nx.connected_components(G), key=len)
            G_sub = G.subgraph(largest)
            if G_sub.number_of_nodes() < 2:
                return 0.0
            return float(nx.diameter(G_sub))
        return float(nx.diameter(G))

    # ─────────────────────────────────────────────────────────────────────
    # Master compute method
    # ─────────────────────────────────────────────────────────────────────

    def compute_all(self) -> MetricResult:
        """
        Compute every metric and return a MetricResult instance.

        Returns
        -------
        MetricResult
            Dataclass holding all metric values and the weights used.
        """
        otc  = self.object_type_count()
        aorc = self.activity_object_relation_count()
        oid  = self.object_interaction_density()
        sar  = self.shared_activity_ratio()
        afo  = self.activity_fan_out()
        re   = self.relation_entropy()
        oc   = self.object_coupling()
        comp = self.composite_complexity(otc, aorc, oid, sar, afo, re, oc)

        oii  = self.object_isolation_index()
        diam = self.interaction_graph_diameter()

        return MetricResult(
            model_name=self.model.name,
            otc=otc, aorc=aorc, oid=oid, sar=sar, afo=afo,
            re=re, oc=oc, composite=comp,
            oii=oii, diam=diam,
            weights=self.weights.copy(),
        )

    # ─────────────────────────────────────────────────────────────────────
    # Pretty-print report
    # ─────────────────────────────────────────────────────────────────────

    @staticmethod
    def print_report(result: MetricResult) -> None:
        """
        Print a formatted report of all computed metrics to stdout.

        Parameters
        ----------
        result : MetricResult
            Output of compute_all().
        """
        sep  = "═" * 62
        print(f"\n{sep}")
        print(f"  OCPN COMPLEXITY REPORT — {result.model_name}")
        print(sep)

        print("\n  ┌─ A) Structural Metrics ────────────────────────────────┐")
        print(f"  │  OTC  – Object-Type Count          : {result.otc:>8}")
        print(f"  │  AORC – Activity–Object Relations  : {result.aorc:>8}")
        print(f"  │  OID  – Object Interaction Density : {result.oid:>8.4f}")
        print("  └───────────────────────────────────────────────────────┘")

        print("\n  ┌─ B) Interaction-Based Metrics ─────────────────────────┐")
        print(f"  │  SAR  – Shared Activity Ratio      : {result.sar:>8.4f}")
        print(f"  │  AFO  – Activity Fan-Out           : {result.afo:>8.4f}")
        print("  └───────────────────────────────────────────────────────┘")

        print("\n  ┌─ C) Distribution-Aware Metrics ────────────────────────┐")
        print(f"  │  RE   – Relation Entropy (bits)    : {result.re:>8.4f}")
        print(f"  │  OC   – Object Coupling            : {result.oc:>8.4f}")
        print("  └───────────────────────────────────────────────────────┘")

        print("\n  ┌─ D) Composite Complexity ──────────────────────────────┐")
        w = result.weights
        print(f"  │  Weights → OTC:{w['w_otc']:.4f} AORC:{w['w_aorc']:.4f} "
              f"OID:{w['w_oid']:.4f} SAR:{w['w_sar']:.4f}")
        print(f"  │           AFO:{w['w_afo']:.4f}  RE:{w['w_re']:.4f}  "
              f"OC:{w['w_oc']:.4f}")
        print(f"  │  C(G) – Composite Score            : {result.composite:>8.4f}")
        print("  └───────────────────────────────────────────────────────┘")

        print("\n  ┌─ E) Diagnostic Metrics (not in composite) ─────────────┐")
        print(f"  │  OII  – Object Isolation Index     : {result.oii:>8.4f}")
        print(f"  │  DIAM – Interaction Graph Diameter : {result.diam:>8.1f}")
        print("  └───────────────────────────────────────────────────────┘")
        print(f"\n{sep}\n")
