# Flight Route Variants Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build three polished flight-route visualization variants (A/B/C), each with a distinct presentation style, and export them as both individual PNGs and a combined PDF deliverable.

**Architecture:** Extend `plot_routes.py` so it can compute reusable network summary data once, then render multiple figure layouts on top of the existing Natural Earth basemap. Keep the code in one script with small helper functions for summary stats, output naming, and figure export to avoid overengineering a tiny course project.

**Tech Stack:** Python, matplotlib, cartopy, csv, collections, pathlib

---

### Task 1: Add failing tests for variant metadata and output paths

**Files:**
- Modify: `D:\Code\airplane\tests\test_plot_routes.py`
- Test: `D:\Code\airplane\tests\test_plot_routes.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_get_render_variants_contains_three_styles(self):
    variants = plot_routes.get_render_variants()
    self.assertEqual(set(variants.keys()), {"A", "B", "C"})

def test_build_output_paths_uses_expected_names(self):
    base_dir = Path("D:/Code/airplane")
    outputs = plot_routes.build_output_paths(base_dir)
    self.assertTrue(str(outputs["A"]).endswith("flight_routes_variant_a.png"))
    self.assertTrue(str(outputs["pdf"]).endswith("flight_routes_showcase.pdf"))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest discover -s tests -v`
Expected: FAIL with missing attributes on `plot_routes`

- [ ] **Step 3: Write minimal implementation**

```python
def get_render_variants():
    return {"A": {}, "B": {}, "C": {}}

def build_output_paths(base_dir: Path):
    return {
        "A": base_dir / "flight_routes_variant_a.png",
        "B": base_dir / "flight_routes_variant_b.png",
        "C": base_dir / "flight_routes_variant_c.png",
        "pdf": base_dir / "flight_routes_showcase.pdf",
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest discover -s tests -v`
Expected: PASS for the new tests

- [ ] **Step 5: Commit**

```bash
git add tests/test_plot_routes.py plot_routes.py
git commit -m "test: cover render variants and output paths"
```

### Task 2: Add failing tests for reusable summary data

**Files:**
- Modify: `D:\Code\airplane\tests\test_plot_routes.py`
- Modify: `D:\Code\airplane\plot_routes.py`

- [ ] **Step 1: Write the failing test**

```python
def test_summarize_network_returns_expected_keys(self):
    airports = {
        "1": {"name": "Alpha", "latitude": 0.0, "longitude": 0.0},
        "2": {"name": "Beta", "latitude": 10.0, "longitude": 10.0},
    }
    route_pairs = [(airports["1"], airports["2"])]
    used_airport_ids = {"1", "2"}

    summary = plot_routes.summarize_network(route_pairs, used_airport_ids, airports)

    self.assertIn("top_hubs", summary)
    self.assertIn("route_lengths_km", summary)
    self.assertIn("kpi_cards", summary)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest discover -s tests -v`
Expected: FAIL with missing `summarize_network`

- [ ] **Step 3: Write minimal implementation**

```python
def summarize_network(route_pairs, used_airport_ids, airports):
    return {
        "top_hubs": [],
        "route_lengths_km": [],
        "kpi_cards": [],
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest discover -s tests -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_plot_routes.py plot_routes.py
git commit -m "test: cover reusable network summary data"
```

### Task 3: Implement reusable summaries and multi-variant rendering

**Files:**
- Modify: `D:\Code\airplane\plot_routes.py`
- Test: `D:\Code\airplane\tests\test_plot_routes.py`

- [ ] **Step 1: Implement summary helpers**

```python
from collections import Counter
from math import asin, cos, radians, sin, sqrt
```

Add helper functions to compute:
- airport connection counts
- top hub airports
- great-circle route lengths
- regional airport counts
- KPI cards for dashboard panels

- [ ] **Step 2: Implement render variants**

Add three layout functions:
- `render_variant_a(...)` for poster/dashboard layout
- `render_variant_b(...)` for high-contrast neon layout
- `render_variant_c(...)` for polished academic/report layout

- [ ] **Step 3: Implement PNG + PDF export**

Add a helper that:
- saves each figure to its dedicated PNG
- appends each figure to `flight_routes_showcase.pdf`

- [ ] **Step 4: Run verification**

Run: `python -m unittest discover -s tests -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add plot_routes.py tests/test_plot_routes.py
git commit -m "feat: add three polished route-map variants"
```

### Task 4: Refresh docs for the new deliverables

**Files:**
- Modify: `D:\Code\airplane\readme.md`

- [ ] **Step 1: Update output documentation**

Document:
- the three variant styles
- the combined PDF output
- any added dependency or runtime expectations

- [ ] **Step 2: Run a quick doc sanity check**

Run: `Get-Content -Encoding UTF8 readme.md`
Expected: references PNG and PDF outputs consistently

- [ ] **Step 3: Commit**

```bash
git add readme.md
git commit -m "docs: describe visualization variants and pdf export"
```

### Task 5: Full render verification

**Files:**
- Modify: `D:\Code\airplane\plot_routes.py` (only if verification reveals issues)

- [ ] **Step 1: Render all outputs**

Run: `python plot_routes.py`
Expected:
- prints summary stats
- writes `flight_routes_variant_a.png`
- writes `flight_routes_variant_b.png`
- writes `flight_routes_variant_c.png`
- writes `flight_routes_showcase.pdf`

- [ ] **Step 2: Confirm files exist**

Run: `Get-Item flight_routes_variant_a.png, flight_routes_variant_b.png, flight_routes_variant_c.png, flight_routes_showcase.pdf`
Expected: all files listed with recent timestamps

- [ ] **Step 3: Final regression check**

Run: `python -m unittest discover -s tests -v`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add plot_routes.py readme.md tests/test_plot_routes.py
git commit -m "chore: verify course-project outputs"
```
