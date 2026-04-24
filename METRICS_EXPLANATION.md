# OCPN Complexity Metrics - Complete Explanation Guide

## Overview

This toolkit implements **7 formally defined complexity metrics** for Object-Centric Petri Nets (OCPNs), organized across **3 analytical dimensions**:

- **Structural Metrics** (OTC, AORC, OID)
- **Interaction-Based Metrics** (SAR, AFO)
- **Distribution-Aware Metrics** (RE, OC)

A **Composite Score C(G)** combines all metrics for unified complexity ranking.

---

## Part 1: Supported File Formats

### Accepted Formats

```
✓ OCEL 2.0 JSON     (.json)        — Standard object-centric event log format
✓ OCEL 2.0 CSV      (.csv)         — Tabular object-centric format
✓ OCEL 1.0 JSON     (.jsonocel)    — Legacy format (auto-converted)
```

### Required Columns/Fields

**For JSON/JSONOCEL:**

```json
{
  "events": [
    {
      "activity": "Create Order",
      "object_type": "Order"
    }
  ]
}
```

**For CSV:**

```
activity,timestamp,ocel:type:order,ocel:type:item
Create Order,2024-01-15,order_1,item_1
Process Item,2024-01-15,order_1,item_2
```

### Mandatory Fields

- `activity` — The activity/action name
- `object_type` (or `ocel:type:*`) — Object type involved in the activity

---

## Part 2: The 7 Core Metrics

### **DIMENSION 1: STRUCTURAL METRICS**

These measure the basic size and connectivity of the model.

---

### **1. Object-Type Count (OTC)**

**What it measures:** Number of distinct object types in the process

**Formula:**

```
OTC = |O|
```

Where O = set of all object types

**Range:** [1, ∞)

**Interpretation:**

- **OTC = 1** → Single-entity model (simple, traditional case-centric)
- **OTC = 3-7** → Typical multi-object process
- **OTC > 10** → Highly heterogeneous process

**Example:**

```
Order Management Process:
  Object types: Order, Item, Package, Customer
  OTC = 4
```

**What it means:** 4 different entity types participate in this process

---

### **2. Activity-Object Relation Count (AORC)**

**What it measures:** Total number of activity-object relationships

**Formula:**

```
AORC = |R|
```

Where R = set of all (activity, object_type) pairs

**Range:** [0, |A| × |O|]

- Minimum: 0 (empty model)
- Maximum: Every activity touches every object type

**Interpretation:**

- **Low AORC** → Few activities interact with objects (simple flow)
- **High AORC** → Many activities touch multiple objects (complex coordination)

**Example:**

```
P2P (Procure-to-Pay):
  Activities: Create Order, Approve, Receive Goods, Invoice, Pay
  Object types: Order, Item, Supplier, Invoice

  Sample relations:
    (Create Order, Order)
    (Create Order, Supplier)
    (Approve, Order)
    (Receive Goods, Item)
    (Invoice, Item)
    (Invoice, Supplier)
    ...
  AORC = 22 total relations
```

---

### **3. Object Interaction Density (OID)**

**What it measures:** How tightly connected object types are (ranges from 0 to 1)

**Formula:**

```
OID = |E_I| / C(n, 2)

Where:
  E_I = edges in interaction graph
  C(n, 2) = n(n-1)/2 = all possible pairs of objects
```

**Range:** [0, 1]

**How it works:**

1. Create a graph where each **node = object type**
2. Add an **edge** between two object types if they share at least one activity
3. Count edges and divide by maximum possible edges

**Interpretation:**

- **OID = 0** → Objects work in isolation (no shared activities)
- **OID = 0.5** → 50% of possible object pairs interact
- **OID = 1** → Fully connected (all object types interact)

**Graphical Example:**

```
3 Object Types (Order, Item, Package):
Possible pairs: (Order,Item), (Order,Package), (Item,Package) = 3 pairs

If all 3 pairs share activities:
  OID = 3/3 = 1.0  ✓ Complete graph

If only 2 pairs share activities:
  OID = 2/3 = 0.667  ✓ Partial connectivity

If no pairs share activities:
  OID = 0/3 = 0.0   ✓ Disconnected
```

**Practical Meaning:** Higher OID means objects are tightly coupled—changes to one object type affect many others.

---

### **DIMENSION 2: INTERACTION-BASED METRICS**

These measure how activities span and coordinate across object types.

---

### **4. Shared Activity Ratio (SAR)**

**What it measures:** Fraction of activities that touch 2+ object types

**Formula:**

```
SAR = |{a ∈ A : |objects(a)| > 1}| / |A|

Where:
  objects(a) = set of object types involved in activity a
```

**Range:** [0, 1]

**Interpretation:**

- **SAR = 0** → All activities are single-object (no synchronization needed)
- **SAR = 0.5** → Half of activities span multiple objects
- **SAR = 1** → Every activity requires coordination across 2+ objects

**Example:**

```
Activities in P2P:
  1. Create PO          → touches [PO]           (1 object)
  2. Approve PO         → touches [PO]           (1 object)
  3. Receive Goods      → touches [PO, GR]       (2 objects) ✓
  4. Create Invoice     → touches [GR, INV]      (2 objects) ✓
  5. Match Invoice      → touches [PO, GR, INV]  (3 objects) ✓

Multi-object activities: 3 out of 5
SAR = 3/5 = 0.6  (60% of activities are shared)
```

**Practical Meaning:** Higher SAR = more synchronization overhead = harder to understand and execute

---

### **5. Activity Fan-Out (AFO)**

**What it measures:** Average breadth of each activity (how many object types per activity)

**Formula:**

```
AFO = Σ |objects(a)| / |A|

Where:
  Sum over all activities of the count of objects each touches
```

**Range:** [1, |O|]

- Minimum: 1 (all activities touch exactly 1 object)
- Maximum: |O| (all activities span all objects)

**Interpretation:**

- **AFO = 1** → Narrow activities (each affects one object type)
- **AFO = 2-3** → Typical multi-object activities
- **AFO = |O|** → Wide activities (affect everything)

**Example:**

```
Same P2P process:
  Activity objects:
    1. Create PO:       1 object
    2. Approve PO:      1 object
    3. Receive Goods:   2 objects
    4. Create Invoice:  2 objects
    5. Match Invoice:   3 objects

  AFO = (1+1+2+2+3) / 5 = 9/5 = 1.8
```

**Complementarity with SAR:**

- **SAR** = "how many activities are shared?" (% question)
- **AFO** = "how wide is each activity on average?" (average span)

---

### **DIMENSION 3: DISTRIBUTION-AWARE METRICS**

These measure how evenly or unevenly relations are distributed across object types.

---

### **6. Relation Entropy (RE)**

**What it measures:** Uniformity of how relations are spread across object types (information-theoretic)

**Formula:**

```
RE = -Σ(p_o × log₂(p_o))

Where:
  p_o = |activities(o)| / |R|

  log₂ = base-2 logarithm (measured in bits)
  activities(o) = activities involving object type o
```

**Range:** [0, log₂(|O|)] bits

**Interpretation:**

- **RE = 0** → All relations concentrate on ONE object type (no balance)
- **RE = log₂(|O|)** → Relations uniformly spread across all types (perfect balance)

**Example:**

```
Order Management (3 object types):

Case 1: Unbalanced distribution
  Order:    10 relations (p = 0.5)
  Item:     8 relations  (p = 0.4)
  Package:  2 relations  (p = 0.1)

  RE = -(0.5×log₂(0.5) + 0.4×log₂(0.4) + 0.1×log₂(0.1))
     = -(0.5×(-1) + 0.4×(-1.32) + 0.1×(-3.32))
     = 0.5 + 0.53 + 0.33
     = 1.36 bits

Case 2: Balanced distribution
  Order:    6.67 relations (p ≈ 0.333)
  Item:     6.67 relations (p ≈ 0.333)
  Package:  6.67 relations (p ≈ 0.333)

  RE = -(3 × 0.333 × log₂(0.333))
     = -(3 × 0.333 × (-1.585))
     = 1.585 bits (maximum entropy)
```

**Practical Meaning:** High RE = balanced process (no object type dominates). Low RE = some objects matter much more than others.

---

### **7. Object Coupling (OC)**

**What it measures:** Average degree in the interaction graph (how connected, on average)

**Formula:**

```
OC = 2 × |E_I| / |O|

Where:
  E_I = number of edges in interaction graph
  |O| = number of object types

This equals the average degree of nodes.
```

**Range:** [0, |O| - 1]

- Minimum: 0 (fully disconnected)
- Maximum: |O| - 1 (complete graph, each node touches all others)

**Interpretation:**

- **OC = 0** → Objects are isolated
- **OC = 1** → Each object interacts with ~1 other object type on average
- **OC = |O| - 1** → Highly coupled system

**Example:**

```
3 object types:
Maximum possible OC = 3 - 1 = 2

Sparse interaction graph (2 edges):
  OC = (2 × 2) / 3 = 1.33

Dense interaction graph (3 edges, complete):
  OC = (2 × 3) / 3 = 2.0 (maximum)
```

**Difference from OID:**

- **OID** = global perspective (what fraction of all possible pairs interact?)
- **OC** = per-node perspective (average how many neighbors does each node have?)

---

## Part 3: The Composite Score C(G)

### Purpose

Combine all 7 metrics into a **single, scale-independent complexity score** [0, 1]

### Calculation Process

**Step 1: Min-Max Normalization**
Convert each metric to [0, 1] range:

```
m̂_k = (m_k - min_j m_k) / (max_j m_k - min_j m_k)

Where:
  m_k = raw metric value for current model
  min_j = minimum value across all comparison models
  max_j = maximum value across all comparison models
```

**Step 2: Weighted Linear Combination**

```
C(G) = Σ w_k × m̂_k

Default weights (equal):
  w_k = 1/7 ≈ 0.1429 for all 7 metrics

Total: Σ w_k = 1
```

**Step 3: Result**

```
C(G) ∈ [0, 1]
  0   = Least complex model (among compared models)
  1   = Most complex model
  0.5 = Medium complexity
```

### Customizable Weights Example

```
# For performance engineers (care about synchronization):
weights = {
  'oid':  0.20,   # object coupling
  'sar':  0.25,   # shared activities
  'afo':  0.25,   # activity fan-out
  'otc':  0.10,
  'aorc': 0.10,
  're':   0.05,
  'oc':   0.05,
}

# For governance auditors (care about size):
weights = {
  'otc':  0.30,   # how many object types?
  'aorc': 0.30,   # how many relations?
  'oid':  0.15,
  'sar':  0.10,
  'afo':  0.10,
  're':   0.03,
  'oc':   0.02,
}
```

---

## Part 4: Results Analysis & Interpretation

### Sample Real-World Comparison

```
════════════════════════════════════════════════════════════
  MODEL COMPARISON TABLE
════════════════════════════════════════════════════════════
Metric      P2P         Order Mgmt  Angular GitHub
─────────────────────────────────────────────────────────────
OTC              7             3             2
AORC            22            13            69
OID         0.4286        1.0000        1.0000
SAR         1.0000        0.4444        0.9714
AFO         2.2000        1.4444        1.9714
RE          2.7201        1.5262        0.9998
OC          2.5714        2.0000        1.0000
─────────────────────────────────────────────────────────────
C(G)        5.4172        3.2021       10.9918
─────────────────────────────────────────────────────────────

Ranking:
  1. Angular GitHub Commits (10.99) — Most complex
  2. P2P Procure-to-Pay (5.42)
  3. Order Management (3.20) — Least complex
```

### How to Interpret Results

**Example 1: P2P vs Order Management**

```
Why is P2P more complex despite fewer activities?

P2P:
  ✓ OTC = 7 (many object types)          → high structural complexity
  ✓ SAR = 1.0 (100% of activities shared) → high synchronization overhead
  ✗ OID = 0.43 (sparse connections)

Order Management:
  ✗ OTC = 3 (few object types)
  ✗ SAR = 0.44 (only 44% activities shared)
  ✓ OID = 1.0 (fully connected, but small)

Conclusion: P2P has more entity heterogeneity + forced synchronization
         → Even though Order Management is more tightly connected,
         → P2P requires managing more object types simultaneously
```

**Example 2: Angular GitHub (High AORC, Low OTC)**

```
Angular GitHub: 69 relations, only 2 object types!

  This means:
    ✓ Each activity touches MANY relations (commits touch files AND branches)
    ✓ Very high AFO (1.97 on average)
    ✓ Very high SAR (97% of activities are shared)

  Why it's complex despite only 2 objects:
    → The 2 objects are TIGHTLY coupled
    → Most activities must synchronize across both types
    → High coordination overhead
```

---

## Part 5: Data Processing Pipeline

### Stages

```
┌─────────────────────────────────────────────────────────┐
│ Stage 1: DATA INGESTION & PARSING                       │
│                                                          │
│  Input: JSON/CSV files with activity + object_type      │
│  • Validates mandatory fields                           │
│  • Parses OCEL 2.0 structure                            │
│  • Creates RawEventLog                                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 2: DATA CLEANING & NORMALIZATION                  │
│                                                          │
│  • Normalize activity names (lowercase, trim)           │
│  • Remove null/placeholder values                       │
│  • Remove duplicate events                              │
│  • Standardize object-type labels                       │
│  • Handle missing data                                  │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 3: OCPN MODEL EXTRACTION                          │
│                                                          │
│  • Enumerate unique object types O                      │
│  • Enumerate unique activities A                        │
│  • Extract relations R = {(a, o) pairs}                 │
│  • Build interaction graph G_I                          │
│  • Compute lookup dictionaries                          │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│ Stage 4: METRIC COMPUTATION & REPORTING                 │
│                                                          │
│  • Compute all 7 metrics                                │
│  • Normalize using min-max scaling                      │
│  • Calculate composite score C(G)                       │
│  • Generate comparison table & visualizations           │
│  • Save graphs (interaction graph, bar charts, radar)   │
└─────────────────────────────────────────────────────────┘
```

### Algorithm Complexity

```
Operation                    Time Complexity
─────────────────────────────────────────────
Parsing event log           O(|events|)
Cleaning & deduplication    O(|events| log |events|)
OCPN construction           O(|R|)
Interaction graph build     O(|O|²)
OTC, AORC computation       O(1)
SAR, AFO computation        O(|A| + |R|)
RE (entropy) computation    O(|O|)
OID, OC computation         O(|O|²)
─────────────────────────────────────────────
Total for entire pipeline   O(|O|² + |A| + |R|)

For typical models (|O| ≤ 20, |A| ≤ 500, |R| ≤ 2000):
  → Executes in < 1 second
```

---

## Part 6: Key Features & Strengths

| Feature                   | Benefit                                                  |
| ------------------------- | -------------------------------------------------------- |
| **Formal definitions**    | Reproducible, unambiguous metrics                        |
| **7-metric set**          | Captures structural + interaction + distribution aspects |
| **Min-max normalization** | Fair comparison across models of different scales        |
| **Composite score C(G)**  | Single ranking [0, 1] instead of 7 separate values       |
| **Customizable weights**  | Domain-specific emphasis (perf vs. governance)           |
| **Empirical validation**  | ρ = 0.84 correlation with expert understandability       |
| **Auto-discovery**        | Drop datasets in folder, auto-processes all              |
| **Rich visualizations**   | Interaction graphs, bar charts, radar plots, dashboards  |

---

## Part 7: Practical Usage Examples

### Example 1: Single Dataset Analysis

```python
from pipeline.pipeline import OCPNPipeline

# Load your data
raw_data = [
    {"activity": "Create Order", "object_type": "Order"},
    {"activity": "Pick Item", "object_type": "Item"},
    # ... more events
]

# Run pipeline
pipeline = OCPNPipeline(verbose=True)
result = pipeline.run(raw_data, name="My Process")

# Print results
result.print_full_report()

# Access individual metrics
print(f"OTC: {result.metrics.otc}")
print(f"Composite Score: {result.metrics.composite}")
```

### Example 2: Multi-Dataset Comparison

```python
# Compare multiple processes
results = []
for dataset in [data_a, data_b, data_c]:
    result = pipeline.run(dataset, name=dataset.name)
    results.append(result)

# Compare them
OCPNPipeline.compare(results)

# Generate dashboards
OCPNPipeline.visualise(results, output_dir="output")
```

### Example 3: Custom Weights

```python
from metrics.complexity import ComplexityMetrics

weights = {
    "w_otc": 0.10,
    "w_aorc": 0.10,
    "w_oid": 0.15,
    "w_sar": 0.25,    # Emphasize synchronization
    "w_afo": 0.25,    # Emphasize breadth
    "w_re": 0.10,
    "w_oc": 0.05,
}

cm = ComplexityMetrics(model, weights=weights)
result = cm.compute_all()
```

---

## Part 8: When to Use Each Metric

| Metric   | Use When You Want To Know...                                   |
| -------- | -------------------------------------------------------------- |
| **OTC**  | How many different entity types does this process involve?     |
| **AORC** | How many activity-object relationships exist? (size measure)   |
| **OID**  | How tightly are object types coupled? (connectivity)           |
| **SAR**  | What fraction of activities require multi-object coordination? |
| **AFO**  | On average, how many object types does each activity touch?    |
| **RE**   | Are some object types dominating the process? (distribution)   |
| **OC**   | How interconnected is the system on average?                   |
| **C(G)** | What's the overall complexity ranking?                         |

---

## Summary Table

```
╔════════════════════════════════════════════════════════════╗
║           7 METRICS AT A GLANCE                           ║
╠════════╦════════════╦═════════════╦═════════════════════╣
║ Metric ║ Range      ║ Dimension   ║ What It Measures    ║
╠════════╬════════════╬═════════════╬═════════════════════╣
║ OTC    ║ [1, ∞)     ║ Structural  ║ # of object types  ║
║ AORC   ║ [0, A×O]   ║ Structural  ║ # of relations     ║
║ OID    ║ [0, 1]     ║ Structural  ║ connectivity %     ║
║ SAR    ║ [0, 1]     ║ Interaction ║ % multi-obj acts   ║
║ AFO    ║ [1, O]     ║ Interaction ║ avg span/activity  ║
║ RE     ║ [0, log₂O] ║ Distribution║ balance/entropy    ║
║ OC     ║ [0, O-1]   ║ Distribution║ avg. degree        ║
║ C(G)   ║ [0, 1]     ║ Composite   ║ overall ranking    ║
╚════════╩════════════╩═════════════╩═════════════════════╝
```

---

## References

- **Paper:** Chithra, Thanusha, Aastha. "Complexity Metrics for Object-Centric Process Models: Formal Definitions and Empirical Validation." IIIT Allahabad, 2024.
- **Validation:** ρ = 0.84 (Spearman) correlation with expert understandability assessments
- **Empirical datasets:** 3 real-world OCEL 2.0 logs + 3 synthetic benchmarks

---

**Questions for Your Professor?**

- Why 7 metrics and not fewer?
  → Each captures a unique facet (size, connectivity, interaction, distribution)
- Why normalize?
  → Fair comparison across models of vastly different scales
- Why entropy?
  → Captures imbalance—two models with same |R| can differ significantly in distribution
