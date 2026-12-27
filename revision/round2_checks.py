"""
round2_checks.py
================
Checks added for the second revision (Reviewer 2, round 2):
  1. propagation of building-segmentation error to the suggestions
  2. position of each rule threshold in its score distribution
  3. expert acceptance under the original and revised suggestions

Usage (from the repository root):
    python revision/round2_checks.py
    python revision/round2_checks.py --grid path/to/AL_urban_grid_results.csv
The --grid file needs bld_coverage, veg_coverage, road_density_km_per_km2 and
geometry (WKT, metres) or x/y columns. By default the processed file in
revision/data is used.
"""
import os, sys, argparse
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from indicators import compute_all
from recommendations import apply_recommendations

ap = argparse.ArgumentParser()
ap.add_argument("--grid", default=os.path.join(HERE, "data", "AL_revised_scores.csv"))
ap.add_argument("--ratings", default=os.path.join(HERE, "data", "expert_matrix_anonymised.csv"),
                help="20 x 8 matrix of Likert ratings (rows in sampling order)")
args = ap.parse_args()
grid = pd.read_csv(args.grid).reset_index(drop=True)
print("Grid:", args.grid, "| cells:", len(grid), "\n")
primary = grid[["cell_id", "bld_coverage", "veg_coverage", "road_density_km_per_km2", "geometry"]]

def suggestions(bc_factor):
    g = primary.copy(); g["bld_coverage"] = (g["bld_coverage"] * bc_factor).clip(0, 1)
    return apply_recommendations(compute_all(g))["recommendations"]

base = suggestions(1.0)
short = lambda x: str(x).split()[0].replace("Urban", "Greening")   # full label -> Integrated / Connectivity / Greening / Maintain
grid["rec_rev"] = base.map(short).values
if "rec_orig" not in grid:
    for c in ("recommendations", "recommendation"):
        if c in pd.read_csv(args.grid, nrows=1):
            grid["rec_orig"] = pd.read_csv(args.grid)[c].map(short).values; break
    else:
        grid["rec_orig"] = "n/a"
print("Revised suggestions:", base.value_counts().to_dict(), "\n")

# 1. Segmentation error. Validation precision 0.570 and recall 0.746 imply the model
#    predicts about 1.31 times the true building area; P/R (0.76) corrects for this on average.
P, R = 0.570, 0.746
rows = [("Bias correction (coverage x %.2f = precision/recall)" % (P / R), 100 * (suggestions(P / R) == base).mean()),
        ("Coverage -10%", 100 * (suggestions(0.9) == base).mean()),
        ("Coverage +10%", 100 * (suggestions(1.1) == base).mean())]
rng = np.random.default_rng(42)
sims = [100 * (suggestions(rng.lognormal(0, 0.2, len(primary))) == base).mean() for _ in range(200)]
seg = pd.DataFrame(rows, columns=["Scenario", "Suggestions unchanged (%)"]).round(1)
seg.loc[len(seg)] = ["Random cell-level error (lognormal, SD 0.2, 200 runs): mean [5th-95th pct]",
                     "%.1f [%.1f-%.1f]" % (np.mean(sims), np.percentile(sims, 5), np.percentile(sims, 95))]
print(seg.to_string(index=False), "\n")

# 2. Threshold positions (share of cells beyond each threshold)
g = compute_all(primary)
pos = pd.DataFrame({"Threshold": ["Composite priority score >= 0.6", "PQI < 0.4", "Network accessibility deficit > 0.5", "Vegetation deficit > 0.6"],
                    "Cells beyond threshold (%)": [100 * (g.composite_priority_score >= .6).mean(), 100 * (g.PQI < .4).mean(),
                                                   100 * (g.network_access_deficit > .5).mean(), 100 * (g.vegetation_deficit > .6).mean()]}).round(1)
print(pos.to_string(index=False), "\n")

# 3. Expert acceptance. The 20 cells were drawn with seed 42; ratings are in expert_matrix_anonymised.csv
M = pd.read_csv(args.ratings, index_col=0)
acc = (M >= 4)
idx = np.random.default_rng(42).choice(grid.index.to_numpy(), size=20, replace=False)
cells = pd.DataFrame({"grid_cell_id": grid.cell_id.values[idx], "original": grid.rec_orig.values[idx],
                      "revised": grid.rec_rev.values[idx]}, index=M.index)
cells["accepted (%)"] = (100 * acc.mean(axis=1)).round(1)
same = cells.original == cells.revised
print(cells.to_string(), "\n")
print("Acceptance: all 20 cells %.1f%% | 17 unchanged cells %.1f%% | changed cells %s %.1f%%" % (
    100 * acc.values.mean(), 100 * acc[same].values.mean(), list(cells.index[~same]), 100 * acc[~same].values.mean()))

print("""
Expected with the study data: segmentation 97.7 / 99.1 / 98.7 / 97.6 [97.3-98.1];
thresholds 25.4 / 20.6 / 64.2 / 15.5; acceptance 81.9% (all), 79.4% (17 unchanged),
95.8% (changed cells 7, 12, 19).""")
