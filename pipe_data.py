"""Standard pipe dimensions per EN 10255 / DIN 2440 (black steel)."""

STEEL_DENSITY = 7850  # kg/m³
WATER_DENSITY = 1000  # kg/m³
GLYCOL_DENSITY = 1040  # kg/m³ (approx 30% ethylene glycol)

PIPE_TABLE = {
    "DN15": {"od": 21.3, "wt": 2.65},
    "DN20": {"od": 26.9, "wt": 2.65},
    "DN25": {"od": 33.7, "wt": 3.25},
    "DN32": {"od": 42.4, "wt": 3.25},
    "DN40": {"od": 48.3, "wt": 3.25},
    "DN50": {"od": 60.3, "wt": 3.65},
    "DN65": {"od": 76.1, "wt": 3.65},
    "DN80": {"od": 88.9, "wt": 4.05},
    "DN100": {"od": 114.3, "wt": 4.50},
    "DN125": {"od": 139.7, "wt": 5.00},
    "DN150": {"od": 165.1, "wt": 5.00},
}

import math

def pipe_weight_per_meter(od_mm: float, wt_mm: float) -> float:
    """Steel pipe weight in kg/m."""
    od = od_mm / 1000
    wt = wt_mm / 1000
    area = math.pi * (od - wt) * wt  # cross-section area [m²]
    return area * STEEL_DENSITY  # kg/m

def fluid_weight_per_meter(od_mm: float, wt_mm: float, density: float) -> float:
    """Fluid weight inside pipe in kg/m."""
    id_mm = od_mm - 2 * wt_mm
    id_m = id_mm / 1000
    area = math.pi * (id_m / 2) ** 2
    return area * density

def insulation_weight_per_meter(od_mm: float, thickness_mm: float, density_kg_m3: float) -> float:
    """Insulation weight in kg/m."""
    r_inner = od_mm / 2 / 1000
    r_outer = (od_mm / 2 + thickness_mm) / 1000
    area = math.pi * (r_outer ** 2 - r_inner ** 2)
    return area * density_kg_m3

def get_fluid_density(fluid_type: str) -> float:
    densities = {"empty": 0, "water": WATER_DENSITY, "glycol": GLYCOL_DENSITY}
    return densities.get(fluid_type.lower(), 0)
