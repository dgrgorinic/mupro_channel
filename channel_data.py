"""Mupro support channel profiles and load tables."""

PROFILES = {
    "27/18": {
        "m_max": 52255,
        "lengths": {
            200: {"1F_cantilever": 522, "1F_center": 1044, "2F_symmetric": 1044, "4F_symmetric": 696},
            300: {"1F_cantilever": 348, "1F_center": 696, "2F_symmetric": 696, "4F_symmetric": 464},
            500: {"1F_cantilever": 209, "1F_center": 418, "2F_symmetric": 418, "4F_symmetric": 278},
        },
    },
    "28/30": {
        "m_max": 98082,
        "lengths": {
            240: {"1F_cantilever": 817, "1F_center": 1634, "2F_symmetric": 1634, "4F_symmetric": 1089},
            400: {"1F_cantilever": 490, "1F_center": 980, "2F_symmetric": 980, "4F_symmetric": 654},
        },
    },
    "38/40": {
        "m_max": 260845,
        "lengths": {
            160: {"1F_cantilever": 3260, "1F_center": 6521, "2F_symmetric": 6521, "4F_symmetric": 4347},
            240: {"1F_cantilever": 2173, "1F_center": 4347, "2F_symmetric": 4347, "4F_symmetric": 2898},
            320: {"1F_cantilever": 1630, "1F_center": 3260, "2F_symmetric": 3260, "4F_symmetric": 2173},
            400: {"1F_cantilever": 1304, "1F_center": 2608, "2F_symmetric": 2608, "4F_symmetric": 1739},
            480: {"1F_cantilever": 1086, "1F_center": 2173, "2F_symmetric": 2173, "4F_symmetric": 1449},
            560: {"1F_cantilever": 931, "1F_center": 1862, "2F_symmetric": 1862, "4F_symmetric": 1241},
            640: {"1F_cantilever": 815, "1F_center": 1630, "2F_symmetric": 1630, "4F_symmetric": 1086},
            720: {"1F_cantilever": 724, "1F_center": 1449, "2F_symmetric": 1449, "4F_symmetric": 966},
            800: {"1F_cantilever": 652, "1F_center": 1304, "2F_symmetric": 1304, "4F_symmetric": 869},
            1040: {"1F_cantilever": 501, "1F_center": 1003, "2F_symmetric": 1003, "4F_symmetric": 669},
        },
    },
    "40/60": {
        "m_max": 514741,
        "lengths": {
            560: {"1F_cantilever": 1838, "1F_center": 3677, "2F_symmetric": 3677, "4F_symmetric": 2451},
            640: {"1F_cantilever": 1608, "1F_center": 3217, "2F_symmetric": 3217, "4F_symmetric": 2145},
            800: {"1F_cantilever": 1287, "1F_center": 2573, "2F_symmetric": 2573, "4F_symmetric": 1716},
            1040: {"1F_cantilever": 990, "1F_center": 1980, "2F_symmetric": 1980, "4F_symmetric": 1320},
        },
    },
    "38/80": {
        "m_max": 676681,
        "lengths": {
            400: {"1F_cantilever": 3383, "1F_center": 6766, "2F_symmetric": 6766, "4F_symmetric": 4511},
            800: {"1F_cantilever": 1691, "1F_center": 3383, "2F_symmetric": 3383, "4F_symmetric": 2255},
        },
    },
}

LOAD_CASES = ["1F_cantilever", "1F_center", "2F_symmetric", "4F_symmetric"]

LOAD_CASE_LABELS = {
    "1F_cantilever": "1F Cantilever (wall hanger)",
    "1F_center": "1F Center",
    "2F_symmetric": "2F Symmetric",
    "4F_symmetric": "4F Symmetric",
}
