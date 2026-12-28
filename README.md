# A Living Reflection — Ecosystem Generator (prototype v0.1)

This is a local, dependency-free prototype that turns a sequence of Person–Value–Consequence (P–V–C) points into a procedural ecological visualization.

## 1. Requirements

- Python 3.10 or later
- A modern web browser
- No third-party Python packages
- No internet connection required after the files are present

## 2. Input format

Each point is `(X, Y, Z)`, with each value an integer from 1 to 6.

```python
[
    (1, 1, 1),
    (3, 2, 3),
    (4, 3, 1),
    (5, 3, 1),
]
```

The axis codebook used by the current project draft is:

- **X — Person:** 1 Self, 2 Family, 3 Friend, 4 Peer, 5 Group, 6 Stranger
- **Y — Value:** 1 Belonging, 2 Respect, 3 Trust, 4 Honesty, 5 Freedom, 6 Care
- **Z — Consequence:** 1 Connection, 2 Identity, 3 Reputation, 4 Security, 5 Opportunity, 6 Well-being

The order and equal spacing are a baseline encoding choice from the project notes. The labels are nominal categories; the code's Euclidean lengths, slopes, means, variances, and ranges are properties of this chosen encoding, not objective psychological quantities. The program therefore describes them as model-space geometry.

## 3. Run it

On Windows, edit `points.json` and double-click `run_windows.bat`. It regenerates the visualization and opens it in your browser.

### Option A — edit `points.json`

Replace the sample list in `points.json` with your participant's complete sequence. Then run:

```bash
python ecosystem_generator.py
```

### Option B — pass the list directly

```bash
python ecosystem_generator.py --points "[(1,1,1),(3,2,3),(4,3,1),(5,3,1)]"
```

### Option C — choose output names

```bash
python ecosystem_generator.py --input points.json --output my_ecosystem.html --metrics my_metrics.json
```

Open the generated HTML file in a browser. It contains the ecosystem visualization and controls. The metrics JSON contains the point-by-point calculations.

## 4. What the program computes

- Consecutive segment vectors, Euclidean lengths, normalized direction vectors, and axis-change flags
- Discrete difference ratios (`ΔY/ΔX`, `ΔZ/ΔX`, and `ΔZ/ΔY`) when denominators are nonzero
- Turn angles from the incoming and outgoing travel vectors (0° means straight through; 180° means reversal)
- Centroid, variance, range, total path length, category frequencies, repeated point combinations, and repeated directed edges

A discrete sequence does not have a true calculus derivative. The program therefore calculates finite differences and ratios, not true partial derivatives.

## 5. How the ecological mapping works

The correspondences below follow the project PDF and are deliberately labeled **design metaphors**:

- **Person → organism motif:** Self/lone oak; Family/wolf pack; Friend/deer herd; Peer/school of fish; Group/bee or ant colony; Stranger/migratory butterfly.
- **Value → environmental motif:** Belonging/connected roots; Respect/tall canopy; Trust/symbiotic fungi; Honesty/clear water; Freedom/open clearing; Care/spring water and flowers.
- **Consequence → landscape motif:** Connection/vines and bridges; Identity/distinct markings; Reputation/visibility and camouflage; Security/stable ground and stones; Opportunity/new shoots; Well-being/local growth-rate variation.
- **Long segments** add a larger transition marker; **dominant axis changes** tint the path by the changing dimension; **turns** add branching twigs; repeated categories concentrate the corresponding motif; varied categories create a more mixed ecosystem.

The browser includes a small illustrative ecological cycle: plants use water and nutrients; fungal/root activity recycles nutrients; animal consumers draw on shared vegetation; flowering activity is supported by pollinator motifs. These are simple programmed rules for a prototype, not a calibrated model of a real ecosystem.

## 6. Limitations and next step

This first version is a **2D projected visualization**, not the final 3D Unity environment. Its purpose is to verify the input pipeline, graph metrics, category-to-ecology translation, and visual continuity. The next development stage is to port the data model and transparent mapping rules into Unity prefabs and a 3D scene.

It is a creative reflection/education tool, not a personality test, mental-health assessment, or treatment. It does not infer the participant's identity, emotional state, diagnosis, or risk. Use fictional or synthetic point sequences for software testing; do not collect personal disclosures or conduct a participant study without the required adult and institutional approvals.
