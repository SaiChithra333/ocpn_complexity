# Quick Reference Cards & Cheat Sheet

## ONE-PAGE METRIC SUMMARY

```
╔═══════════════════════════════════════════════════════════════════════════╗
║                     7 METRICS QUICK REFERENCE CARD                       ║
╠════════╦═════════╦════════════════════╦════════════════╦═════════════════╣
║Metric  ║Range    ║Formula             ║When to Use     ║Key Insight      ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║OTC     ║[1,∞)    ║|O|                 ║Count entities  ║More=more complex║
║        ║         ║                    ║in process      ║                 ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║AORC    ║[0,A×O]  ║|R|                 ║Count total     ║More=bigger       ║
║        ║         ║                    ║connections     ║architecture      ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║OID     ║[0,1]    ║|E_I| / C(n,2)      ║Check coupling  ║1=tight, 0=loose  ║
║        ║         ║                    ║                ║                 ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║SAR     ║[0,1]    ║multiobj_acts / tot ║Sync overhead?  ║1=always sync     ║
║        ║         ║activities          ║                ║0=independent     ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║AFO     ║[1,|O|]  ║Σ|objects(a)| / |A|║Avg breadth?    ║1=narrow, |O|=wide║
║        ║         ║                    ║                ║                 ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║RE      ║[0,log₂O]║-Σ(p_o × log₂ p_o)  ║Distribution?   ║High=balanced     ║
║        ║         ║bits                ║                ║Low=concentrated  ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║OC      ║[0,|O|-1]║2|E_I| / |O|        ║Avg coupling?   ║Avg degree in     ║
║        ║         ║                    ║                ║interaction graph ║
╠════════╬═════════╬════════════════════╬════════════════╬═════════════════╣
║C(G)    ║[0,1]    ║Σw_k × m̂_k          ║Overall rank?   ║Composite score   ║
║        ║         ║                    ║                ║in comparison     ║
╚════════╩═════════╩════════════════════╩════════════════╩═════════════════╝
```

---

## THE 3 DIMENSIONS EXPLAINED

### 🏗️ STRUCTURAL (What's the size?)

```
OTC  = Number of entity types
AORC = Total connections
OID  = Connectivity ratio

Think: "Is the architecture big? How many pieces? Are they wired together?"
```

### 🔗 INTERACTION (How do activities span?)

```
SAR = % of activities crossing boundaries
AFO = Average objects per activity

Think: "Do activities work in silos or do they need coordination?"
```

### ⚙️ DISTRIBUTION (Is it balanced?)

```
RE = How balanced are the relations?
OC = Average degree in the network

Think: "Does one object type dominate? Or is it spread evenly?"
```

---

## REAL-WORLD COMPARISON AT A GLANCE

### Three Real Datasets Ranked by Complexity

```
RANKING BY COMPLEXITY (C(G))
════════════════════════════════════════════════════════════════

🥇 ANGULAR GITHUB (C=10.99) — Most Complex
   ├─ Why: 2 objects but MAXIMALLY coupled
   ├─ SAR=0.97 (every activity touches both)
   ├─ AORC=69 (massive for just 2 types!)
   └─ Key: Coupling > Count

🥈 P2P PROCUREMENT (C=5.42) — Medium
   ├─ Why: 7 objects but sparse connections
   ├─ SAR=1.0 (ALL activities multi-object)
   ├─ OID=0.43 (not all pairs interact)
   └─ Key: Multiple types but fragmented

🥉 ORDER MANAGEMENT (C=3.20) — Least Complex
   ├─ Why: Only 3 objects, lower complexity overall
   ├─ SAR=0.44 (many single-object activities)
   ├─ AFO=1.44 (narrow activities)
   └─ Key: Small + somewhat independent
```

### Visual Comparison

```
STRUCTURAL COMPLEXITY (Size)
Order Mgmt:     ███
P2P:            ██████
Angular:        ███

INTERACTION OVERHEAD (Activity Span)
Order Mgmt:     ███ (44% shared)
P2P:            ███████████ (100% shared!)
Angular:        ██████████ (97% shared)

DISTRIBUTION BALANCE
Order Mgmt:     ███████ (1.53 bits)
P2P:            ██████████ (2.72 bits, good spread)
Angular:        ██████████ (0.999 bits, concentrated)

OVERALL COMPLEXITY
Order Mgmt:     ███
P2P:            ██████
Angular:        ██████████ (Most complex!)
```

---

## METRIC INTERPRETATION GUIDE

### For Any Metric Value, Ask Yourself:

#### OTC - Object Types

```
OTC = 1  → Traditional, single-perspective process (rare in reality)
OTC = 2-3 → Simple multi-entity process
OTC = 5-7 → Typical enterprise process
OTC > 10 → Very heterogeneous, hard to manage holistically
```

#### AORC - Relations

```
AORC < 10    → Small process
AORC = 10-30 → Medium process
AORC = 30-50 → Complex, lots of touchpoints
AORC > 50    → Highly interconnected
```

#### OID - Connectivity

```
OID < 0.3    → Fragmented (objects often work independently)
OID = 0.3-0.7 → Moderate (some clusters, not all connected)
OID > 0.7    → Tightly knit (hard to modify one object in isolation)
```

#### SAR - Synchronization

```
SAR = 0      → All activities are single-object (unrealistic for OCPM)
SAR < 0.5    → Most activities independent, some coordination
SAR = 0.5-0.8 → Regular cross-object activities
SAR > 0.8    → Almost always coordinating (high overhead)
SAR = 1.0    → EVERY activity requires coordination (maximum overhead!)
```

#### AFO - Activity Breadth

```
AFO = 1.0    → All activities narrow (touch 1 object)
AFO = 1.5-2  → Mixed (some activities narrow, some wider)
AFO = 2.5-3  → Broad activities (many objects per activity)
AFO > 3      → Activities span most/all object types
```

#### RE - Distribution Balance

```
RE near 0      → One object type dominates all relations (bottleneck!)
RE = 0.5×max   → Moderate balance
RE = max       → Perfect balance (each object equally important)
      (log₂|O|)
```

#### OC - Average Coupling

```
OC = 0      → No connections (unrealistic for connected process)
OC = 1      → Each object connects to ~1 other (sparse)
OC = 2-3    → Each connects to 2-3 others (typical)
OC = |O|-1  → Fully connected (all objects touch all others)
```

---

## FORMULAS MADE SIMPLE

### For Presentations (Use These Simplified Versions)

```
OTC: Count distinct object types
     → Ask: "How many entity types?"

AORC: Count all activity-object pairs
     → Ask: "How many connections total?"

OID: Edges / Maximum possible edges
     → Ask: "What fraction of object pairs interact?"
     → Think: "Fully connected = 1.0, Isolated = 0.0"

SAR: Multi-object activities / All activities
     → Ask: "What % require coordination?"

AFO: Average = Total objects touched / Number of activities
     → Ask: "On average, how many objects per activity?"

RE: -Σ(p × log₂(p)) for each object
    → Ask: "Are relations balanced or skewed?"
    → Think: "Low = concentrated, High = spread out"

OC: Average degree = (2 × Edges) / Number of objects
    → Ask: "What's the average connection count?"

C(G): Weighted sum of normalized metrics
     → Ask: "What's the overall ranking?"
     → Think: "0=simplest, 1=most complex in comparison set"
```

---

## DECISION TREE: Which Metric Answers What?

```
                          COMPLEXITY QUESTION
                                 ↓
                    ┌────────────┼────────────┐
                    ↓            ↓            ↓
              STRUCTURAL    INTERACTION   DISTRIBUTION
                    ↓            ↓            ↓
          ┌─────────┼─────────┐  ├──────┬────┤  ├─────────┬─────────┤
          ↓         ↓         ↓  ↓      ↓    ↓  ↓         ↓         ↓
         OTC       AORC      OID SAR   AFO  RE   OC       C(G)
          ↓         ↓         ↓  ↓      ↓    ↓  ↓         ↓         ↓
    How many    How many   How   What   On   Are  What's  What's
    entities?   relations? tight? %     avg  the  the avg the
                           are   sync?  span balance degree? overall
                           they?         per per?         rank?
                                        act?
```

---

## COMMON COMPARISONS

### P2P vs Order Management: Why is P2P More Complex?

```
                P2P (5.42)          Order (3.20)
────────────────────────────────────────────────
Size           OTC=7, AORC=22      OTC=3, AORC=13
Connectivity   OID=0.43 (sparse)   OID=1.0 (tight)
Sync overhead  SAR=1.0 ← 100%!     SAR=0.44 ← only 44%
Breadth        AFO=2.2             AFO=1.44
────────────────────────────────────────────────
Winner for:    More types ✓        More connected ✓
               More sync ✓         Narrower ✓

Result: Despite Order being MORE connected, P2P is MORE COMPLEX
        because EVERY P2P activity requires sync (SAR=1.0)
```

### Angular vs P2P: Coupling vs Count

```
                Angular (10.99)     P2P (5.42)
────────────────────────────────────────────────
Object types   2 (fewer!)          7 (more)
Relations      69 (many!)          22 (fewer)
Ratio          69/2 = 34.5         22/7 = 3.1
SAR            0.97 (both touch)   1.0 (both touch)
────────────────────────────────────────────────
Key insight:   Even though FEWER object types,
               MUCH TIGHTER coupling makes it
               MORE COMPLEX overall
```

---

## WHAT TO SAY WHEN EXPLAINING TO NON-TECHNICAL PEOPLE

### Explaining OTC

```
"Imagine organizing a company. With 1 department (OTC=1), it's simple.
With 5 departments (OTC=5), it's complex. With 15 (OTC=15), very complex.
Same idea with process entities."
```

### Explaining SAR

```
"SAR measures: 'How often do tasks need input from multiple people
to do their job?' If SAR=0, everyone works alone. If SAR=1, everyone's
job depends on coordinating with others."
```

### Explaining OID

```
"OID is like a team network. With OID=0, nobody talks to anyone else.
With OID=1, everyone talks to everyone. Higher OID = change one thing,
affects many others."
```

### Explaining RE

```
"RE checks balance. If one person (object type) does most of the work,
RE is low (concentrated). If everyone contributes equally, RE is high
(balanced). Both can be problems—maybe that one person is a bottleneck!"
```

### Explaining C(G)

```
"C(G) is like a 'complexity grade' from 0 (simple) to 1 (complex).
It combines all 7 measurements into one number so you can quickly
rank processes by how hard they are to understand and manage."
```

---

## CHEAT SHEET: MEMORIZATION TRICKS

### The "Magic 3" Dimensions

```
STRUCTURAL  = Architecture (HOW MANY things? HOW CONNECTED?)
INTERACTION = Choreography (DO ACTIVITIES DANCE TOGETHER?)
DISTRIBUTION = Fairness (IS WORK BALANCED OR BOTTLENECKED?)
```

### Metric Pairs (Why We Have 2 in Each Dimension)

```
STRUCTURAL:
  OTC + AORC        = Quantity metrics (raw counts)
  OID               = Quality metric (connectivity %)

INTERACTION:
  SAR              = Percentage (what % cross?)
  AFO              = Average (on average, how many?)

DISTRIBUTION:
  RE               = Information theory (entropy/balance)
  OC               = Graph theory (average degree)
```

### Range Mnemonics

```
OTC: [1, ∞)        = At least 1 type, can be many
AORC: [0, A×O]     = 0 if nothing, max if everything
OID: [0, 1]        = Binary: no (0) or yes (1)
SAR: [0, 1]        = Percentage: 0% to 100%
AFO: [1, |O|]      = Minimum 1 (singular), max |O| (all)
RE: [0, log₂|O|]   = 0 to information bits
OC: [0, |O|-1]     = 0 to fully connected
C(G): [0, 1]       = 0 (best) to 1 (worst)
```

---

## REAL-WORLD PATTERNS TO RECOGNIZE

### Pattern 1: High SAR + Low OID

```
What it means: Most activities need coordination, but objects are sparse
Problem: Forced synchronization with weak connections (fragmented!)
Example: Complex procurement where every step requires approval from
         different departments that don't normally interact
```

### Pattern 2: High OID + Low SAR

```
What it means: Objects are tightly connected, but activities are narrow
Problem: Unused capacity—objects could cooperate more
Example: Fully integrated ERP system where modules rarely work together
```

### Pattern 3: High AFO + High OID

```
What it means: Activities are broad AND objects are well-connected
Problem: Highly coupled system, hard to change
Example: Legacy system with deep interdependencies
```

### Pattern 4: Low AFO + Low OID

```
What it means: Narrow activities, loosely connected
Benefit: Good separation of concerns, easy to maintain
Example: Microservices architecture
```

### Pattern 5: High RE

```
What it means: Relations distributed fairly evenly
Benefit: No single bottleneck
Example: Democratic organization where tasks spread across teams
```

### Pattern 6: Low RE

```
What it means: One or few object types dominate
Risk: Bottleneck! That entity is critical to many activities
Example: All orders go through one approval department
```

---

## FINAL EXAM PREP

### If Your Professor Asks...

**"What's the highest possible OID?"**
→ 1.0 (fully connected, every pair interacts)

**"What does SAR=1.0 mean?"**
→ Every single activity spans at least 2 object types

**"Why would a process have high OTC but low AORC?"**
→ Many object types but few actual connections between them

**"Which metric best predicts expert complexity rating?"**
→ OID (Object Interaction Density), ρ = 0.79

**"If I have 5 object types and OC = 2, how many edges in the interaction graph?"**
→ edges = (OC × |O|) / 2 = (2 × 5) / 2 = 5 edges

**"What's the difference between OID and OC?"**
→ OID = global connectivity (% of all possible pairs)
OC = local average (avg connections per node)

**"Why normalize metrics?"**
→ They operate on different scales (OTC: [1,∞), SAR: [0,1], RE: [0,log₂|O|])
Without normalization, large-scale metrics would dominate composite score

**"Can C(G) be calculated for a single model?"**
→ Technically yes (it's just a weighted sum), but C(G) is most meaningful in
comparison contexts where min-max normalization makes sense

---
