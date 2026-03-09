"""F1 team colors, palettes, and metadata (2022-2025)."""

DNF_STATUSES = ["Finished", "+1 Lap", "+2 Laps", "+3 Laps"]

COMPOUND_COLORS = {
    "SOFT": "#FF3333",
    "MEDIUM": "#FFC733",
    "HARD": "#CCCCCC",
    "INTERMEDIATE": "#39B54A",
    "WET": "#0067FF",
}

TEAM_COLORS = {
    "Red Bull Racing":    {"primary": "#3671C6", "secondary": "#FFD700", "accent": "#1B2A4A"},
    "Ferrari":            {"primary": "#E8002D", "secondary": "#FFEB3B", "accent": "#7A0018"},
    "Mercedes":           {"primary": "#27F4D2", "secondary": "#000000", "accent": "#00A19C"},
    "McLaren":            {"primary": "#FF8000", "secondary": "#47C7FC", "accent": "#B25800"},
    "Aston Martin":       {"primary": "#229971", "secondary": "#CEDC00", "accent": "#135E46"},
    "Alpine":             {"primary": "#FF87BC", "secondary": "#0093CC", "accent": "#2293D1"},
    "Williams":           {"primary": "#64C4FF", "secondary": "#012564", "accent": "#003C78"},
    "AlphaTauri":         {"primary": "#4E7C9B", "secondary": "#FFFFFF", "accent": "#2B4562"},
    "RB":                 {"primary": "#6692FF", "secondary": "#FFFFFF", "accent": "#1A3B7A"},
    "Alfa Romeo":         {"primary": "#C92D4B", "secondary": "#2E2E2E", "accent": "#7A1B2E"},
    "Haas F1 Team":       {"primary": "#B6BABD", "secondary": "#E10600", "accent": "#6C6F71"},
    "Sauber":             {"primary": "#52E252", "secondary": "#006341", "accent": "#2B8B2B"},
    "Cadillac":           {"primary": "#FFD700", "secondary": "#1C1C1C", "accent": "#B8960F"},
}

# Shortened/display aliases for team names used in fastf1
TEAM_ALIASES = {
    "Red Bull Racing":    ["Red Bull", "Red Bull Racing"],
    "Ferrari":            ["Ferrari"],
    "Mercedes":           ["Mercedes", "Mercedes-AMG"],
    "McLaren":            ["McLaren"],
    "Aston Martin":       ["Aston Martin"],
    "Alpine":             ["Alpine", "Alpine F1 Team"],
    "Williams":           ["Williams"],
    "AlphaTauri":         ["AlphaTauri"],
    "RB":                 ["RB", "Racing Bulls"],
    "Alfa Romeo":         ["Alfa Romeo", "Alfa Romeo Racing"],
    "Haas F1 Team":       ["Haas", "Haas F1 Team"],
    "Sauber":             ["Sauber", "Kick Sauber"],
    "Cadillac":           ["Cadillac"],
}

DRIVER_ABBREVIATIONS = {
    "VER": "Max Verstappen",
    "PER": "Sergio Perez",
    "HAM": "Lewis Hamilton",
    "RUS": "George Russell",
    "LEC": "Charles Leclerc",
    "SAI": "Carlos Sainz",
    "NOR": "Lando Norris",
    "PIA": "Oscar Piastri",
    "ALO": "Fernando Alonso",
    "STR": "Lance Stroll",
    "GAS": "Pierre Gasly",
    "OCO": "Esteban Ocon",
    "ALB": "Alexander Albon",
    "SAR": "Logan Sargeant",
    "TSU": "Yuki Tsunoda",
    "RIC": "Daniel Ricciardo",
    "DEV": "Nyck de Vries",
    "MAG": "Kevin Magnussen",
    "HUL": "Nico Hulkenberg",
    "BOT": "Valtteri Bottas",
    "ZHO": "Zhou Guanyu",
    "LAW": "Liam Lawson",
    "COL": "Franco Colapinto",
    "BEA": "Oliver Bearman",
    "DOO": "Jack Doohan",
    "HAD": "Isack Hadjar",
    "ANT": "Andrea Kimi Antonelli",
    "BOR": "Gabriel Bortoleto",
}


def get_team_color(team_name: str, variant: str = "primary") -> str:
    """Get a team color. Falls back to generic grey."""
    for canonical, aliases in TEAM_ALIASES.items():
        if team_name in aliases or team_name == canonical:
            return TEAM_COLORS[canonical].get(variant, "#888888")
    # Fuzzy fallback
    for canonical, colors in TEAM_COLORS.items():
        if canonical.lower() in team_name.lower() or team_name.lower() in canonical.lower():
            return colors.get(variant, "#888888")
    return "#888888"


def get_team_palette(team_name: str) -> list[str]:
    """Return [primary, secondary, accent] for a team."""
    for canonical, aliases in TEAM_ALIASES.items():
        if team_name in aliases or team_name == canonical:
            c = TEAM_COLORS[canonical]
            return [c["primary"], c["secondary"], c["accent"]]
    return ["#888888", "#AAAAAA", "#555555"]


def get_driver_name(abbreviation: str) -> str:
    """Get full name from 3-letter code."""
    return DRIVER_ABBREVIATIONS.get(abbreviation, abbreviation)
