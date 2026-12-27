"""
indicators.py
=============
Morphological indicators and composite scores (revised specification, Revision 1).

The framework operates on three primary measurements per grid cell (building
coverage, vegetation coverage, road density). From these it derives five
morphological proxies, a Perceptual Quality Index (PQI), three deficit
indicators and a composite priority score (CPS). Every formula corresponds to an
equation in the paper (Sections 2.3.4 and 2.3.5) and docs/indicators.md.

Changes from the original submission:
- PQI no longer contains (1 - enclosure), which duplicated openness.
- Imageability is morphological distinctiveness: |BC_i - mean BC of the 8
  neighbouring cells|, normalised, instead of the square root of BC.
- The former risk indicators are relabelled as morphology-based prioritisation
  scores: spatial quality deficit (SQD), vegetation deficit (VD), network
  accessibility deficit (NAD), combined into the composite priority score (CPS).
  The old column names are kept as aliases so earlier outputs still load.
"""

import re
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

PQI_WEIGHTS = (0.3125, 0.25, 0.25, 0.1875)   # greenness, openness, walkability, imageability
CPS_WEIGHTS = (0.4, 0.3, 0.3)                # SQD, VD, NAD


def minmax(x):
    """Min-max normalise a series to [0, 1]."""
    x = pd.Series(x).astype(float)
    return (x - x.min()) / (x.max() - x.min() + 1e-9)


def _centroids_xy(grid):
    """Cell centroids in metres, from x/y columns or from a WKT 'geometry' column."""
    if {"x", "y"}.issubset(grid.columns):
        return grid[["x", "y"]].to_numpy(float)
    def centroid(wkt):
        pts = np.array([[float(a) for a in p.split()] for p in re.findall(r"[-\d\.]+ [-\d\.]+", str(wkt))])[:-1]
        return pts.mean(axis=0)
    c = np.vstack(grid["geometry"].apply(centroid).values)
    lat = np.radians(c[:, 1].mean())
    return np.c_[c[:, 0] * 111320 * np.cos(lat), c[:, 1] * 110540]


def neighbour_mean(grid, values):
    """Mean of `values` over the 8 neighbouring cells (queen contiguity)."""
    xy = _centroids_xy(grid)
    tree = cKDTree(xy)
    step = np.median(tree.query(xy, k=2)[0][:, 1])
    nbrs = tree.query_ball_point(xy, r=step * 1.6)
    v = np.asarray(values, float)
    return np.array([v[[j for j in n if j != i]].mean() if len(n) > 1 else v[i] for i, n in enumerate(nbrs)])


def compute_perceptual_indicators(grid):
    """
    Adds greenness, openness, enclosure, walkability and imageability.
    Requires bld_coverage, veg_coverage, road_density_km_per_km2 and geometry (or x, y).
    Indicators are overhead morphological proxies, not measures of perceived quality.
    """
    grid = grid.copy()
    bc = grid["bld_coverage"].clip(0, 1)
    grid["greenness"] = minmax(grid["veg_coverage"])
    grid["openness"] = 1 - bc
    grid["enclosure"] = bc
    grid["walkability"] = (minmax(grid["road_density_km_per_km2"]) * (1 - minmax(bc))).clip(0, 1)
    grid["imageability"] = minmax(np.abs(bc.values - neighbour_mean(grid, bc.values)))
    return grid


def compute_pqi(grid, weights=PQI_WEIGHTS):
    """PQI_i = 0.3125 G + 0.25 O + 0.25 W + 0.1875 Im (weights sum to one)."""
    grid = grid.copy()
    wg, wo, ww, wi = weights
    grid["PQI"] = (wg * grid["greenness"] + wo * grid["openness"]
                   + ww * grid["walkability"] + wi * grid["imageability"]).clip(0, 1)
    return grid


def compute_priority_scores(grid, weights=CPS_WEIGHTS):
    """Deficit indicators and the composite priority score CPS = 0.4 SQD + 0.3 VD + 0.3 NAD."""
    grid = grid.copy()
    grid["spatial_quality_deficit"] = (1 - grid["PQI"]).clip(0, 1)
    grid["vegetation_deficit"] = (1 - grid["greenness"]).clip(0, 1)
    grid["network_access_deficit"] = ((1 - minmax(grid["road_density_km_per_km2"])) * (1 - grid["walkability"])).clip(0, 1)
    a, b, c = weights
    grid["composite_priority_score"] = (a * grid["spatial_quality_deficit"] + b * grid["vegetation_deficit"]
                                        + c * grid["network_access_deficit"]).clip(0, 1)
    # aliases for the column names used in the original submission
    grid["sprawl_score"] = grid["spatial_quality_deficit"]
    grid["envdeg_score"] = grid["vegetation_deficit"]
    grid["infra_deficiency"] = grid["network_access_deficit"]
    grid["combined_risk"] = grid["composite_priority_score"]
    return grid


def compute_all(grid):
    """Full pipeline: indicators -> PQI -> deficit indicators -> composite priority score."""
    return compute_priority_scores(compute_pqi(compute_perceptual_indicators(grid)))
