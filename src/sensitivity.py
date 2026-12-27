"""
sensitivity.py
==============
Weighting sensitivity and decision stability (paper Section 2.5.3, Section 3.4, Table 3).

Rank correlations show whether PQI orderings are stable; they do not show that
suggestions are stable. This module therefore also recomputes the composite
priority score and the rule outputs for each weighting and for +/-0.05 shifts in
each rule threshold, and reports the share of cells whose suggestion is unchanged.
"""

import pandas as pd
from scipy.stats import spearmanr
from indicators import compute_pqi, compute_priority_scores, PQI_WEIGHTS
from recommendations import apply_recommendations, THRESHOLDS

SCHEMES = {
    "Equal weights": (0.25, 0.25, 0.25, 0.25),
    "Greenness-dominant": (0.40, 0.20, 0.20, 0.20),
    "Accessibility-dominant": (0.20, 0.20, 0.40, 0.20),
}


def _suggestions(grid, weights=PQI_WEIGHTS, t=THRESHOLDS):
    g = compute_priority_scores(compute_pqi(grid, weights))
    return g["PQI"], apply_recommendations(g, t)["recommendations"]


def decision_stability(grid):
    """grid: output of indicators.compute_perceptual_indicators. Returns a summary table."""
    base_pqi, base = _suggestions(grid)
    rows = []
    for name, w in SCHEMES.items():
        pqi, rec = _suggestions(grid, w)
        rows.append({"Scenario": name, "Spearman rho vs baseline PQI": round(spearmanr(base_pqi, pqi)[0], 3),
                     "Suggestions unchanged (%)": round(100 * (rec == base).mean(), 1)})
    for key in THRESHOLDS:
        for s in (-0.05, 0.05):
            t = dict(THRESHOLDS); t[key] = round(t[key] + s, 2)
            rows.append({"Scenario": f"{key.upper()} threshold {t[key]:.2f}",
                         "Suggestions unchanged (%)": round(100 * (_suggestions(grid, t=t)[1] == base).mean(), 1)})
    for s in (-0.05, 0.05):
        t = {k: round(v + s, 2) for k, v in THRESHOLDS.items()}
        rows.append({"Scenario": f"All thresholds {s:+.2f}",
                     "Suggestions unchanged (%)": round(100 * (_suggestions(grid, t=t)[1] == base).mean(), 1)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    import sys
    from indicators import compute_perceptual_indicators
    grid = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "revision/data/AL_revised_scores.csv")
    print(decision_stability(compute_perceptual_indicators(grid)).to_string(index=False))
