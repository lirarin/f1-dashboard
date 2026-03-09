"""Data loading and caching utilities."""

import streamlit as st
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data"


@st.cache_data(ttl=None)
def load_results() -> pd.DataFrame:
    path = DATA_DIR / "results.parquet"
    if not path.exists():
        st.error(f"Missing data file: {path}. Run `prepare_data.py` first.")
        st.stop()
    return pd.read_parquet(path)


@st.cache_data(ttl=None)
def load_weather() -> pd.DataFrame | None:
    path = DATA_DIR / "weather.parquet"
    if not path.exists():
        return None
    return pd.read_parquet(path)


@st.cache_data(ttl=None)
def load_laps() -> pd.DataFrame:
    path = DATA_DIR / "laps.parquet"
    if not path.exists():
        st.error(f"Missing data file: {path}. Run `prepare_data.py` first.")
        st.stop()
    return pd.read_parquet(path)


# ── Derived / convenience queries ──

def race_results(df: pd.DataFrame) -> pd.DataFrame:
    """Filter results to race sessions only."""
    return df[df["SessionType"] == "R"].copy()


def quali_results(df: pd.DataFrame) -> pd.DataFrame:
    """Filter results to qualifying sessions only."""
    return df[df["SessionType"] == "Q"].copy()


def resolve_driver_col(df: pd.DataFrame) -> str:
    """Return the driver identifier column name present in df."""
    return "Abbreviation" if "Abbreviation" in df.columns else "Driver"


def resolve_team_col(df: pd.DataFrame) -> str:
    """Return the team name column name present in df."""
    return "TeamName" if "TeamName" in df.columns else "Team"


def get_unique_drivers(df: pd.DataFrame) -> list[str]:
    """Return sorted list of unique driver abbreviations."""
    col = "Abbreviation" if "Abbreviation" in df.columns else "Driver"
    return sorted(df[col].dropna().unique().tolist())


def get_unique_teams(df: pd.DataFrame) -> list[str]:
    """Return sorted list of unique team names."""
    col = "TeamName" if "TeamName" in df.columns else "Team"
    return sorted(df[col].dropna().unique().tolist())


def get_unique_circuits(df_laps: pd.DataFrame) -> list[str]:
    """Return sorted list of unique event names."""
    return sorted(df_laps["EventName"].dropna().unique().tolist())


def get_events_for_year(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Get event list for a given year."""
    subset = df[df["Year"] == year]
    return subset[["RoundNumber", "EventName"]].drop_duplicates().sort_values("RoundNumber")
