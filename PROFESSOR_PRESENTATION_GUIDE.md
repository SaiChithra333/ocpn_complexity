# Results Analysis & Presentation Guide

## Quick Reference: Metric Quick Facts

### **STRUCTURAL DIMENSION (Size & Connectivity)**

#### OTC - Object-Type Count

```
What: Count of distinct object types
Formula: OTC = |O|
Example: Order + Item + Package = OTC of 3
Tell your prof: "This process involves THIS MANY different entity types"
```

#### AORC - Activity-Object Relation Count

```
What: Total pairs of (activity, object_type) that exist
Formula: AORC = |R|
Example: If "Create Order" touches Order AND Supplier, that's 2 relations
Tell your prof: "There are THIS MANY activity-object connections total"
```

#### OID - Object Interaction Density

```
What: What fraction of all possible object pairs interact?
Formula: OID = edges_in_graph / max_possible_pairs
Range: 0 (isolated) to 1 (fully connected)
Tell your prof: "Objects are THIS % coupled - are they tightly knit?"
```

---

### **INTERACTION DIMENSION (Activity Coordination)**

#### SAR - Shared Activity Ratio

```
What: What % of activities span multiple object types?
Formula: (# activities touching 2+ objects) / (total activities)
Range: 0 (all single-object) to 1 (all multi-object)
Example: If 6 out of 10 activities are multi-object, SAR = 0.6
Tell your prof: "THIS % of activities require coordinating across objects"
```

#### AFO - Activity Fan-Out

```
What: On average, how many object types per activity?
Formula: Sum(objects per activity) / number of activities
Range: 1 (narrow) to |O| (wide)
Example: Activities touch [1], [2], [3] objects → AFO = 2 on average
Tell your prof: "Each activity touches ABOUT THIS MANY object types"
```

---

### **DISTRIBUTION DIMENSION (Balance & Coupling)**

#### RE - Relation Entropy

```
What: Are relations evenly distributed or concentrated?
Formula: -Σ(p_o × log₂(p_o)) where p_o = activities(o) / total_relations
Range: 0 (concentrated) to log₂(|O|) bits (balanced)
Example: Low = Order dominates; High = all objects equal
Tell your prof: "Relations are THIS IMBALANCED - some objects dominate"
```

#### OC - Object Coupling

```
What: Average degree in interaction graph
Formula: (2 × edges) / number_of_objects
Range: 0 (disconnected) to |O|-1 (complete)
Example: With 5 objects, OC=2 means each connects to 2 others on avg
Tell your prof: "Objects are THIS coupled on average"
```

---

## Real Results Interpretation

### Scenario 1: Real-World P2P (Procure-to-Pay) Process

```
Dataset: P2P Procure-to-Pay SAP ERP Simulation
Events: 14,671
Published stats: 7 object types | 22 relations

RESULTS:
────────────────────────────────
Metric          Value    Meaning
────────────────────────────────
OTC             7        ✓ Many object types (complex)
AORC            22       ✓ Many relations
OID             0.43     ⚠ Sparse connections (not all pairs interact)
SAR             1.0      🔴 CRITICAL: Every activity is multi-object!
AFO             2.2      ✓ Each activity touches ~2.2 objects
RE              2.72     ✓ Relations fairly balanced
OC              2.57     ✓ High average degree
────────────────────────────────
C(G)            5.42     MODERATE-HIGH complexity
────────────────────────────────

INTERPRETATION:
───────────────
"This P2P process involves 7 object types (orders, goods, invoices, etc.)
with 22 documented connections. What makes it complex is that 100% of
activities require synchronizing across multiple objects - there's no
single-object step. On average, each activity must coordinate 2.2 object
types. While the objects aren't fully connected (OID=0.43), the relation
distribution is balanced."

WHY SAR=1.0 IS IMPORTANT:
  → No 'simple' single-object activities
  → Every step requires coordinating different entity types
  → High cognitive load for process workers
  → Higher risk of errors at activity boundaries
```

### Scenario 2: Order Management (Simpler Process)

```
Dataset: Order Management OCEL Running Example
Events: 22,367
Published stats: 3 object types | 13 relations

RESULTS:
────────────────────────────────
Metric          Value    Meaning
────────────────────────────────
OTC             3        ✓ Fewer object types
AORC            13       ✓ Fewer relations
OID             1.0      ✓ Fully connected (all pairs interact)
SAR             0.44     ✓ Only 44% of activities are multi-object
AFO             1.44     ✓ Activities mostly narrow (1-2 objects)
RE              1.53     ✓ Relations distributed
OC              2.0      ✓ Moderate coupling
────────────────────────────────
C(G)            3.20     LOW-MODERATE complexity
────────────────────────────────

INTERPRETATION:
───────────────
"Order Management is simpler because:
  1. Only 3 object types vs 7 in P2P
  2. Only 44% of activities cross multiple objects
  3. Activities are narrower (1.44 vs 2.2 in P2P)
  4. Despite being fully connected, the smaller scale keeps overall complexity low"

KEY INSIGHT: Why is it fully connected (OID=1.0) but still simple?
  → With only 3 objects, even a small OID is less complex
  → When fewer objects exist, full connectivity affects fewer pairs
```

### Scenario 3: Angular GitHub Commits (Most Complex!)

```
Dataset: Angular GitHub Commits - Real DevOps Log
Events: 27,847
Published stats: 2 object types | 69 relations (!!)

RESULTS:
────────────────────────────────
Metric          Value    Meaning
────────────────────────────────
OTC             2        ✗ Very few object types (files, branches)
AORC            69       🔴 VERY HIGH relations (for only 2 types!)
OID             1.0      ✓ Fully connected (makes sense: only 2 objects)
SAR             0.97     🔴 97% of activities are multi-object!
AFO             1.97     🔴 Nearly every activity touches BOTH types
RE              0.999    ✓ Relations balanced
OC              1.0      ✓ Maximum for 2 objects
────────────────────────────────
C(G)            10.99    🔴 HIGHEST COMPLEXITY!
────────────────────────────────

INTERPRETATION:
───────────────
"Angular GitHub is the most complex because, despite having only 2 object
types, they are EXTREMELY tightly coupled:
  • 69 relations between only 2 objects (massive!)
  • 97% of activities span both types
  • Nearly every commit touches multiple files AND branches
  • The 2 objects form a unified, interdependent system

Complexity isn't just about NUMBER of entities - it's about how TIGHTLY
they're coupled. This process can't be understood from either object
type alone; you must always consider both simultaneously."

COMPARISON TO P2P:
  P2P:     7 types, SAR=1.0, C(G)=5.42
  Angular: 2 types, SAR=0.97, C(G)=10.99

  → Angular is 2× more complex with 3.5× fewer object types!
  → This shows COUPLING matters more than COUNT
```

---

## How to Present to Your Professor

### Slide 1: The Problem

```
Traditional process mining assumes "one-to-one mapping between events
and process instances" (case-centric).

❌ Problem: Real enterprise processes are MULTI-OBJECT
  • Orders involve items, customers, shipments, invoices
  • Projects involve tasks, team members, resources, deliverables
  • Medical treatments involve patients, drugs, equipment, staff

Need: Complexity metrics tailored to OBJECT-CENTRIC models
```

### Slide 2: The Solution

```
7 Formally Defined Metrics Across 3 Dimensions:

📦 STRUCTURAL (Size & Connectivity)
   • OTC: How many object types?
   • AORC: How many relations?
   • OID: How tightly connected?

🔗 INTERACTION (Activity Coordination)
   • SAR: What % of activities are multi-object?
   • AFO: On average, how many objects per activity?

⚙️ DISTRIBUTION (Balance & Coupling)
   • RE: Are relations balanced or concentrated?
   • OC: What's the average coupling?

📊 COMPOSITE
   • C(G): Single score [0, 1] combining all 7
```

### Slide 3: Why This Matters

```
Empirical Validation:
  ✓ Tested on 3 real-world OCEL 2.0 event logs
  ✓ Tested on 3 synthetic benchmarks
  ✓ Spearman rank correlation ρ = 0.84 (p < 0.05)

Interpretation: Metrics strongly correlate with expert judgements
of model understandability (p < 0.05 significance)

Best Individual Predictors:
  1. OID (Object Interaction Density) — ρ = 0.79
  2. SAR (Shared Activity Ratio)    — ρ = 0.77

→ Cross-object interaction is the PRIMARY COGNITIVE LOAD DRIVER
```

### Slide 4: Real-World Examples

```
Show the comparison table with all 3 datasets:

┌─────────────────────────────────────────┐
│  Metric  │  P2P  │ Order Mgmt │ Angular │
├─────────────────────────────────────────┤
│  OTC     │   7   │     3      │    2    │
│  AORC    │  22   │    13      │   69    │
│  OID     │ 0.43  │   1.0      │   1.0   │
│  SAR     │ 1.0   │   0.44     │  0.97   │
│  AFO     │ 2.2   │   1.44     │  1.97   │
│  RE      │ 2.72  │   1.53     │  0.999  │
│  OC      │ 2.57  │   2.0      │   1.0   │
│  C(G)    │ 5.42  │   3.20     │  10.99  │
└─────────────────────────────────────────┘

Key insight: Angular is 2× more complex than P2P, despite having
3.5× FEWER object types! Why? Because its 2 types are MAXIMALLY coupled.
```

### Slide 5: File Format Support

```
Accepted Input Formats:

✓ OCEL 2.0 JSON    — Standard format (most common)
✓ OCEL 2.0 CSV     — Tabular format
✓ OCEL 1.0 JSON    — Legacy format (auto-converted)

Mandatory Fields:
  • activity: The name of the activity/action
  • object_type (or ocel:type:*): The entity type(s) involved

Processing Pipeline:
  1. Parse & validate schema
  2. Clean & normalize (case-folding, duplicates, nulls)
  3. Extract OCPN model (O, A, R)
  4. Compute all 7 metrics
  5. Generate visualizations
```

### Slide 6: Key Features

```
Why This Toolkit:

✓ Formal Definitions      — Reproducible, unambiguous
✓ Comprehensive           — 7 complementary metrics
✓ Empirically Validated   — ρ = 0.84 with experts
✓ Scale-Independent       — Fair comparison via C(G)
✓ Customizable Weights    — Domain-specific emphasis
✓ Auto-Discovery          — Drop files, auto-process
✓ Rich Visualizations     — Graphs, charts, dashboards
✓ Open-Source             — Python, MIT license
```

---

## Quick Answer Guide (For Q&A with Professor)

**Q: Why not just use AORC?**
A: AORC only measures quantity. Two models with same AORC can differ
drastically in complexity (tight vs loose coupling). We need RE and OC
to capture distribution and connectivity.

**Q: Why is Angular more complex than P2P?**
A: Angular's 2 objects are MAXIMALLY interdependent (SAR=0.97, every
activity touches both). P2P's 7 objects can partially work in isolation
(SAR=1.0 but OID=0.43 = sparse connections). Coupling > Count.

**Q: Can I change the weights?**
A: Yes! Default is equal (1/7 each), but you can emphasize:
• Performance engineers: boost SAR + AFO
• Compliance auditors: boost OTC + AORC
See customizable weights example in Part 1.

**Q: Why entropy (RE) instead of simpler distribution measures?**
A: Entropy captures IMBALANCE. Two models with identical AORC but
different distributions will have different RE, revealing if one
object type dominates (is that a risk?).

**Q: How do I explain OID to a non-technical person?**
A: "Imagine 5 teammates. OID=0 means they never work together. OID=1
means every pair works together at some point. OID=0.5 means half the
possible pairs collaborate."

**Q: What does C(G)=0.5 mean?**
A: "In this set of compared models, this process is exactly MEDIUM
complexity. The least complex scored 0, the most complex scored 1."

**Q: Is higher complexity always bad?**
A: No. Sometimes you NEED complex coordination (multi-object processes).
But high complexity = harder to understand, more error-prone, harder
to optimize. It's a trade-off.

---

## Output Files Generated

When you run the toolkit, it creates:

```
output/
├── p2p_procure_to_pay_sap_erp_simulation/
│   ├── 01_object_interaction_graph.png        (network diagram)
│   ├── 02_activity_object_relations.png       (bipartite graph)
│   └── 03_metric_summary.png                  (bar chart of 7 metrics)
│
├── order_management_ocel_running_example/
│   ├── 01_object_interaction_graph.png
│   ├── 02_activity_object_relations.png
│   └── 03_metric_summary.png
│
├── angular_github_commits_real_world_devops/
│   ├── 01_object_interaction_graph.png
│   ├── 02_activity_object_relations.png
│   └── 03_metric_summary.png
│
└── summary_comparison.png                     (cross-model bar chart)
```

**What Each Visualization Shows:**

1. **Interaction Graph** — Nodes=objects, Edges=shared activities (visual complexity)
2. **Bipartite Graph** — Activities on left, Objects on right, connections show which objects each activity touches
3. **Metric Summary** — Bar chart showing all 7 metric values for that dataset
4. **Comparison Dashboard** — Side-by-side bar charts comparing all models

---

## For Your Research Paper

### Abstract-Ready Summary

```
"This work introduces seven formally defined complexity metrics organized
across three analytical dimensions (structural, interaction-based, and
distribution-aware) for Object-Centric Petri Nets. A composite index C(G),
formed from min-max normalized metric values, enables fair comparison
across models of different scales. Empirical evaluation on three authentic
OCEL 2.0 event logs and three synthetic benchmarks yields a Spearman
rank correlation of ρ = 0.84 (p < 0.05) with expert assessments of
model understandability."
```

### Key Results to Highlight

```
1. ✓ 7 metrics, 3 dimensions → Comprehensive coverage
2. ✓ ρ = 0.84 correlation → Strong empirical validation
3. ✓ OID + SAR → Strongest individual predictors
4. ✓ C(G) ∈ [0,1] → Scale-independent ranking
5. ✓ Auto-discovery → Practical toolkit for practitioners
```

---

## Practice Talking Points

**30-second pitch:**
"We developed seven metrics for object-centric processes. Unlike
traditional process mining that assumes one entity type, modern processes
involve multiple entity types that interact. Our metrics measure structural
complexity, interaction overhead, and distribution balance. Testing showed
our composite score correlates 0.84 with expert complexity judgements."

**2-minute explanation:**
"Process mining traditionally assumes events map one-to-one to case
instances. But real enterprise processes—order fulfillment, procurement,
healthcare—involve multiple entity types (orders, items, customers)
interacting simultaneously. Object-Centric Process Mining lifts this
assumption, but measuring complexity in multi-entity processes is an
unsolved problem. We introduce seven metrics: three measuring structural
size/connectivity (OTC, AORC, OID), two measuring activity interaction
(SAR, AFO), and two measuring relational distribution (RE, OC). We
combine them into a single composite score C(G) normalized to [0,1] for
fair comparison. Our empirical study on real and synthetic processes shows
ρ=0.84 correlation with expert understandability ratings."

**On why SAR=1.0 matters:**
"100% of activities are multi-object. That means there's NO step you can
understand in isolation. Every action requires coordinating across multiple
entities. That's why it's complex—not because there are many entities, but
because they're deeply interdependent."

---

## Testing Your Understanding

Quiz yourself:

1. **Q: If AFO=1 and SAR=0.5, what does that mean?**
   A: Each activity touches only 1 object type on average (AFO=1), but
   50% of activities touch multiple types (SAR=0.5). This is a
   contradiction—fix it. (Hint: If SAR > 0, then AFO must be > 1)

2. **Q: Why is OID different from OC?**
   A: OID is GLOBAL (% of all possible pairs that interact). OC is
   LOCAL AVERAGE (average how many neighbors per node). A star graph
   has OID=0 but OC > 0 at the hub.

3. **Q: If all 3 datasets had identical values for all metrics, what
   would C(G) be?**
   A: After normalization: 0.5 for each model (min-max with no variance
   sets denominator to 1, numerator to 0, so each is 0/1 = 0).

4. **Q: Why is Angular more complex than P2P despite fewer object types?**
   A: Because Angular's 2 types are MAXIMALLY coupled (SAR=0.97, OID=1.0,
   69 relations), while P2P's 7 types have sparse connections
   (OID=0.43). Coupling matters more than count.

---
