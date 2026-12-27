"""
recommendations.py
==================
Rule-based planning recommendation engine (paper Stage 5).

Translates the composite diagnostic indices into planning recommendations
across four intervention categories using an ordered decision cascade.

Every threshold is disclosed. Because the logic is rule-based rather than
learned, any recommendation can be traced to the exact indicator condition
that produced it , the mechanism through which the framework supports
transparency and accountability (see docs/recommendation-logic.md).
"""

import pandas as pd


# Recommendation category labels
INTEGRATED   = "Integrated intervention (green corridors, walkability retrofit, mixed use)"
CONNECTIVITY = "Connectivity and active travel infrastructure"
GREENING     = "Urban greening and blue-green infrastructure"
MAINTAIN     = "Maintain and monitor"
GREEN_INTEGRATED = INTEGRATED   # name used in the original submission

THRESHOLDS = {"cps": 0.6, "pqi": 0.4, "nad": 0.5, "vd": 0.6}


def recommend(row, t=THRESHOLDS):
    """
    Ordered rules; the first rule that applies gives the single suggestion
    (paper Section 2.4, Table 1):
      1. composite priority score >= 0.6 and PQI < 0.4   -> integrated
      2. network accessibility deficit > 0.5              -> connectivity
      3. vegetation deficit > 0.6                         -> greening
      4. otherwise                                        -> maintain and monitor
    Thresholds are heuristic screening values, not calibrated against planning
    decisions; their influence is tested in sensitivity.py and revision/.
    Suggestions indicate where an intervention type deserves examination; they
    do not assess feasibility.
    """
    if row["composite_priority_score"] >= t["cps"] and row["PQI"] < t["pqi"]:
        return INTEGRATED
    if row["network_access_deficit"] > t["nad"]:
        return CONNECTIVITY
    if row["vegetation_deficit"] > t["vd"]:
        return GREENING
    return MAINTAIN


def apply_recommendations(grid, t=THRESHOLDS):
    """Adds column 'recommendations'. Requires the columns produced by indicators.compute_all."""
    grid = grid.copy()
    grid["recommendations"] = grid.apply(recommend, axis=1, t=t)
    return grid


def recommendation_summary(grid):
    """Frequency table of suggestions across the grid."""
    return grid["recommendations"].value_counts().rename_axis("recommendation").reset_index(name="count")
