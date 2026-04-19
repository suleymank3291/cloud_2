ROUTES = {
    "R1": {
        "color": "#e74c3c",
        "stops": ["S1", "S2", "S3", "S4"],
        "name": "Kırmızı Hat"
    },
    "R2": {
        "color": "#3498db",
        "stops": ["S5", "S6", "S7", "S8", "S9"],
        "name": "Mavi Hat"
    },
    "R3": {
        "color": "#2ecc71",
        "stops": ["S10", "S11", "S12", "S13"],
        "name": "Yeşil Hat"
    }
}

STOPS = {
    "S1":  {"stop_id": "S1",  "stop_name": "Merkez",      "svg_x": 80,  "svg_y": 280},
    "S2":  {"stop_id": "S2",  "stop_name": "Park",         "svg_x": 240, "svg_y": 180},
    "S3":  {"stop_id": "S3",  "stop_name": "Hastane",      "svg_x": 420, "svg_y": 140},
    "S4":  {"stop_id": "S4",  "stop_name": "Üniversite",   "svg_x": 600, "svg_y": 190},
    "S5":  {"stop_id": "S5",  "stop_name": "Garaji",       "svg_x": 100, "svg_y": 420},
    "S6":  {"stop_id": "S6",  "stop_name": "Çarşı",        "svg_x": 270, "svg_y": 360},
    "S7":  {"stop_id": "S7",  "stop_name": "İstasyon",     "svg_x": 430, "svg_y": 320},
    "S8":  {"stop_id": "S8",  "stop_name": "Belediye",     "svg_x": 590, "svg_y": 360},
    "S9":  {"stop_id": "S9",  "stop_name": "Sahil",        "svg_x": 730, "svg_y": 310},
    "S10": {"stop_id": "S10", "stop_name": "Okul",         "svg_x": 190, "svg_y": 480},
    "S11": {"stop_id": "S11", "stop_name": "Spor Salonu",  "svg_x": 380, "svg_y": 460},
    "S12": {"stop_id": "S12", "stop_name": "AVM",          "svg_x": 560, "svg_y": 440},
    "S13": {"stop_id": "S13", "stop_name": "Sanayi",       "svg_x": 710, "svg_y": 470},
}

# position: float index along route stops (0.0 = first stop, 1.0 = second stop, etc.)
BUSES = [
    {"bus_id": "B1", "route_id": "R1", "capacity": 50, "position": 0.0},
    {"bus_id": "B2", "route_id": "R1", "capacity": 50, "position": 1.5},
    {"bus_id": "B3", "route_id": "R2", "capacity": 60, "position": 0.0},
    {"bus_id": "B4", "route_id": "R2", "capacity": 60, "position": 2.0},
    {"bus_id": "B5", "route_id": "R3", "capacity": 45, "position": 0.0},
    {"bus_id": "B6", "route_id": "R3", "capacity": 45, "position": 1.5},
]

# (start_hour, end_hour, density_factor)
DENSITY_SCHEDULE = [
    (7,  9,  1.0),
    (9,  12, 0.6),
    (12, 13, 0.7),
    (13, 17, 0.5),
    (17, 19, 1.0),
    (19, 22, 0.4),
    (22, 24, 0.1),
    (0,  7,  0.1),
]
