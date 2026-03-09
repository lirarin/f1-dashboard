"""Circuit metadata for F1 circuits on the 2022–2025 calendar."""

# Keys match the EventName values from FastF1 (the "Grand Prix" event name).
# length_km: official track length in km
# turns: number of corners
# laps: standard race distance in laps
# drs_zones: number of DRS zones
# location: City / Country
CIRCUIT_DATA: dict[str, dict] = {
    "Bahrain Grand Prix": {
        "location": "Sakhir, Bahrain",
        "length_km": 5.412,
        "turns": 15,
        "laps": 57,
        "drs_zones": 3,
    },
    "Saudi Arabian Grand Prix": {
        "location": "Jeddah, Saudi Arabia",
        "length_km": 6.174,
        "turns": 27,
        "laps": 50,
        "drs_zones": 3,
    },
    "Australian Grand Prix": {
        "location": "Melbourne, Australia",
        "length_km": 5.278,
        "turns": 16,
        "laps": 58,
        "drs_zones": 4,
    },
    "Japanese Grand Prix": {
        "location": "Suzuka, Japan",
        "length_km": 5.807,
        "turns": 18,
        "laps": 53,
        "drs_zones": 2,
    },
    "Chinese Grand Prix": {
        "location": "Shanghai, China",
        "length_km": 5.451,
        "turns": 16,
        "laps": 56,
        "drs_zones": 2,
    },
    "Miami Grand Prix": {
        "location": "Miami, USA",
        "length_km": 5.412,
        "turns": 19,
        "laps": 57,
        "drs_zones": 3,
    },
    "Emilia Romagna Grand Prix": {
        "location": "Imola, Italy",
        "length_km": 4.909,
        "turns": 19,
        "laps": 63,
        "drs_zones": 2,
    },
    "Monaco Grand Prix": {
        "location": "Monaco",
        "length_km": 3.337,
        "turns": 19,
        "laps": 78,
        "drs_zones": 1,
    },
    "Spanish Grand Prix": {
        "location": "Barcelona, Spain",
        "length_km": 4.657,
        "turns": 16,
        "laps": 66,
        "drs_zones": 2,
    },
    "Canadian Grand Prix": {
        "location": "Montréal, Canada",
        "length_km": 4.361,
        "turns": 14,
        "laps": 70,
        "drs_zones": 2,
    },
    "Austrian Grand Prix": {
        "location": "Spielberg, Austria",
        "length_km": 4.318,
        "turns": 10,
        "laps": 71,
        "drs_zones": 3,
    },
    "British Grand Prix": {
        "location": "Silverstone, UK",
        "length_km": 5.891,
        "turns": 18,
        "laps": 52,
        "drs_zones": 2,
    },
    "Hungarian Grand Prix": {
        "location": "Budapest, Hungary",
        "length_km": 4.381,
        "turns": 14,
        "laps": 70,
        "drs_zones": 2,
    },
    "Belgian Grand Prix": {
        "location": "Spa-Francorchamps, Belgium",
        "length_km": 7.004,
        "turns": 19,
        "laps": 44,
        "drs_zones": 2,
    },
    "Dutch Grand Prix": {
        "location": "Zandvoort, Netherlands",
        "length_km": 4.259,
        "turns": 14,
        "laps": 72,
        "drs_zones": 2,
    },
    "Italian Grand Prix": {
        "location": "Monza, Italy",
        "length_km": 5.793,
        "turns": 11,
        "laps": 53,
        "drs_zones": 2,
    },
    "Azerbaijan Grand Prix": {
        "location": "Baku, Azerbaijan",
        "length_km": 6.003,
        "turns": 20,
        "laps": 51,
        "drs_zones": 2,
    },
    "Singapore Grand Prix": {
        "location": "Singapore",
        "length_km": 4.940,
        "turns": 23,
        "laps": 62,
        "drs_zones": 3,
    },
    "United States Grand Prix": {
        "location": "Austin, USA",
        "length_km": 5.513,
        "turns": 20,
        "laps": 56,
        "drs_zones": 2,
    },
    "Mexico City Grand Prix": {
        "location": "Mexico City, Mexico",
        "length_km": 4.304,
        "turns": 17,
        "laps": 71,
        "drs_zones": 3,
    },
    "São Paulo Grand Prix": {
        "location": "São Paulo, Brazil",
        "length_km": 4.309,
        "turns": 15,
        "laps": 71,
        "drs_zones": 2,
    },
    "Las Vegas Grand Prix": {
        "location": "Las Vegas, USA",
        "length_km": 6.201,
        "turns": 17,
        "laps": 50,
        "drs_zones": 2,
    },
    "Qatar Grand Prix": {
        "location": "Lusail, Qatar",
        "length_km": 5.380,
        "turns": 16,
        "laps": 57,
        "drs_zones": 2,
    },
    "Abu Dhabi Grand Prix": {
        "location": "Abu Dhabi, UAE",
        "length_km": 5.281,
        "turns": 16,
        "laps": 58,
        "drs_zones": 2,
    },
}


def get_circuit_data(event_name: str) -> dict | None:
    """Return metadata for the given event name, or None if not found."""
    # Exact match first
    if event_name in CIRCUIT_DATA:
        return CIRCUIT_DATA[event_name]
    # Fuzzy: check if event_name contains any known key (handles e.g. sprint weekend naming)
    for key, val in CIRCUIT_DATA.items():
        if key.lower() in event_name.lower() or event_name.lower() in key.lower():
            return val
    return None
