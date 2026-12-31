"""Orchard block planner: geometry, yield band and harvest window.

Everything here is arithmetic you can check by hand: a planting grid, a canopy
area, a yield band, and accumulated heat from a daily temperature series.
No model is trained and nothing is guessed at run time; the numbers a block
returns are the numbers the formulas give.
"""

import math

SQ_METRES_PER_HECTARE = 10000.0


def trees_per_hectare(row_spacing_m, tree_spacing_m):
    """Trees in a rectangular grid, as extension services count them."""
    if row_spacing_m <= 0 or tree_spacing_m <= 0:
        raise ValueError("spacings must be positive")
    return SQ_METRES_PER_HECTARE / (row_spacing_m * tree_spacing_m)


def trees_in_block(width_m, length_m, row_spacing_m, tree_spacing_m):
    """Whole trees that fit in a block, rows across the width."""
    if min(width_m, length_m, row_spacing_m, tree_spacing_m) <= 0:
        raise ValueError("block and spacing must be positive")
    rows = int(width_m // row_spacing_m)
    per_row = int(length_m // tree_spacing_m)
    return {"rows": rows, "per_row": per_row, "trees": rows * per_row}


def canopy_cover(trees, mature_radius_m, area_m2):
    """Share of the ground the mature canopies cover, capped at 1."""
    if area_m2 <= 0:
        raise ValueError("area must be positive")
    covered = trees * math.pi * mature_radius_m ** 2
    return min(1.0, covered / area_m2)


def yield_band(trees, min_kg, max_kg):
    """Total crop if every tree gives between min_kg and max_kg."""
    if min_kg < 0 or max_kg < min_kg:
        raise ValueError("yield range must be ordered and non-negative")
    return {"low_kg": trees * min_kg, "high_kg": trees * max_kg}


def growing_degree_days(temps_c, base_c):
    """Sum of (mean daily temperature - base) over days above the base."""
    if not temps_c:
        return 0.0
    total = 0.0
    for t in temps_c:
        excess = t - base_c
        if excess > 0:
            total += excess
    return total


def harvest_window(daily_means, base_c, target_gdd):
    """Day index where accumulated heat first reaches the target, or None."""
    if target_gdd <= 0:
        raise ValueError("target must be positive")
    total = 0.0
    for day, t in enumerate(daily_means, start=1):
        excess = t - base_c
        if excess > 0:
            total += excess
            if total >= target_gdd:
                return {"day": day, "gdd": round(total, 1)}
    return None


def plan(width_m, length_m, row_spacing_m, tree_spacing_m, mature_radius_m,
         min_kg, max_kg, daily_means, base_c, target_gdd):
    """One call the page makes: the whole block, in one dictionary."""
    grid = trees_in_block(width_m, length_m, row_spacing_m, tree_spacing_m)
    area = width_m * length_m
    band = yield_band(grid["trees"], min_kg, max_kg)
    window = harvest_window(daily_means, base_c, target_gdd)
    return {
        "rows": grid["rows"],
        "per_row": grid["per_row"],
        "trees": grid["trees"],
        "area_m2": round(area, 1),
        "trees_per_hectare": round(trees_per_hectare(row_spacing_m, tree_spacing_m), 1),
        "canopy_cover": round(canopy_cover(grid["trees"], mature_radius_m, area), 4),
        "low_kg": round(band["low_kg"], 1),
        "high_kg": round(band["high_kg"], 1),
        "gdd_season": round(growing_degree_days(daily_means, base_c), 1),
        "harvest_day": window["day"] if window else None,
        "harvest_gdd": window["gdd"] if window else None,
    }
