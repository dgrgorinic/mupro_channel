"""Core calculation logic for pipe loads and channel selection."""

import math
from pipe_data import (
    PIPE_TABLE,
    pipe_weight_per_meter,
    fluid_weight_per_meter,
    insulation_weight_per_meter,
    get_fluid_density,
)
from channel_data import PROFILES, LOAD_CASES

G = 9.81  # m/s²


def calc_pipe_load(dn: str, fluid: str, span_m: float,
                   insulation_thickness_mm: float = 0,
                   insulation_density: float = 0) -> dict:
    pipe = PIPE_TABLE[dn]
    od, wt = pipe["od"], pipe["wt"]

    w_pipe = pipe_weight_per_meter(od, wt)
    w_fluid = fluid_weight_per_meter(od, wt, get_fluid_density(fluid))
    w_insul = 0.0
    if insulation_thickness_mm > 0 and insulation_density > 0:
        w_insul = insulation_weight_per_meter(od, insulation_thickness_mm, insulation_density)

    total_kg_per_m = w_pipe + w_fluid + w_insul
    total_kg = total_kg_per_m * span_m
    force_n = total_kg * G

    return {
        "dn": dn,
        "od": od,
        "wt": wt,
        "fluid": fluid,
        "span_m": span_m,
        "insulation_mm": insulation_thickness_mm,
        "insulation_density": insulation_density,
        "weight_pipe_kg_m": w_pipe,
        "weight_fluid_kg_m": w_fluid,
        "weight_insul_kg_m": w_insul,
        "total_kg_m": total_kg_per_m,
        "total_kg": total_kg,
        "force_n": force_n,
    }


def find_valid_channels(total_force_n: float, load_case: str) -> list:
    results = []
    for profile_name, profile in PROFILES.items():
        for length_mm, loads in profile["lengths"].items():
            max_load = loads[load_case]
            if max_load >= total_force_n:
                margin = ((max_load - total_force_n) / max_load) * 100
                results.append({
                    "profile": profile_name,
                    "length_mm": length_mm,
                    "max_load_n": max_load,
                    "actual_load_n": round(total_force_n, 1),
                    "margin_pct": round(margin, 1),
                    "m_max": profile["m_max"],
                })
    results.sort(key=lambda r: (r["profile"], r["length_mm"]))
    return results


def best_per_profile(results: list) -> list:
    """Return shortest valid length for each profile."""
    seen = {}
    for r in results:
        p = r["profile"]
        if p not in seen or r["length_mm"] < seen[p]["length_mm"]:
            seen[p] = r
    return sorted(seen.values(), key=lambda r: r["length_mm"])
