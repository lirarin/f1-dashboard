"""Circuit track map rendering using FastF1 telemetry and Plotly."""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from src.config.theme import plotly_layout


def _rotate(xy, *, angle: float):
    """Rotate 2-D coordinates (array of shape [n,2] or [2]) by angle (radians)."""
    rot_mat = np.array(
        [[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]]
    )
    return np.matmul(xy, rot_mat)


def _ff1_cache_dir() -> str:
    """Return a writable FastF1 cache directory (works locally and on Streamlit Cloud)."""
    import os
    from pathlib import Path
    local = Path("ff1_cache")
    if local.exists() or not os.environ.get("HOME", "").startswith("/home"):
        return str(local)
    # Streamlit Cloud / read-only filesystems → use /tmp
    tmp = Path("/tmp/ff1_cache")
    tmp.mkdir(exist_ok=True)
    return str(tmp)


@st.cache_data(ttl=None, show_spinner=False)
def _load_circuit_map_data(event_name: str, year: int) -> dict | None:
    """Fetch and cache circuit map + corner data from FastF1."""
    try:
        import fastf1

        fastf1.Cache.enable_cache(_ff1_cache_dir())
        session = fastf1.get_session(year, event_name, "Q")
        session.load(laps=True, telemetry=True, weather=False, messages=False)

        lap = session.laps.pick_fastest()
        if lap is None or (hasattr(lap, "empty") and lap.empty):
            return None

        pos = lap.get_pos_data()
        if pos is None or pos.empty:
            return None

        circuit_info = session.get_circuit_info()
        track = pos.loc[:, ("X", "Y")].to_numpy()
        track_angle = float(circuit_info.rotation / 180 * np.pi)
        corners = (
            circuit_info.corners[["Number", "Letter", "X", "Y", "Angle"]]
            .to_dict("records")
        )

        return {
            "track": track.tolist(),
            "track_angle": track_angle,
            "corners": corners,
        }
    except Exception:
        return None


def draw_circuit_map(
    event_name: str,
    year: int,
    theme: dict,
    height: int = 380,
    offset_length: int = 500,
) -> go.Figure | None:
    """
    Return a Plotly figure of the circuit layout with numbered corner annotations.
    Returns None if FastF1 data cannot be loaded.
    """
    data = _load_circuit_map_data(event_name, year)
    if data is None:
        return None

    track = np.array(data["track"])
    track_angle = data["track_angle"]
    corners = data["corners"]

    rotated_track = _rotate(track, angle=track_angle)

    fig = go.Figure()

    # ── Track outline ──
    fig.add_trace(
        go.Scatter(
            x=rotated_track[:, 0],
            y=rotated_track[:, 1],
            mode="lines",
            line=dict(color=theme["accent"], width=4),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    # ── Corner annotations ──
    offset_vector = np.array([offset_length, 0])
    line_x, line_y = [], []
    bubble_x, bubble_y, bubble_labels = [], [], []

    for corner in corners:
        offset_angle = corner["Angle"] / 180 * np.pi
        off = _rotate(offset_vector, angle=offset_angle)

        text_xy = _rotate(
            [corner["X"] + off[0], corner["Y"] + off[1]], angle=track_angle
        )
        track_xy = _rotate([corner["X"], corner["Y"]], angle=track_angle)

        line_x += [track_xy[0], text_xy[0], None]
        line_y += [track_xy[1], text_xy[1], None]

        bubble_x.append(text_xy[0])
        bubble_y.append(text_xy[1])
        bubble_labels.append(f"{corner['Number']}{corner['Letter']}")

    # Connector lines
    fig.add_trace(
        go.Scatter(
            x=line_x,
            y=line_y,
            mode="lines",
            line=dict(color=theme["text_muted"], width=1),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    # Corner bubbles
    fig.add_trace(
        go.Scatter(
            x=bubble_x,
            y=bubble_y,
            mode="markers+text",
            marker=dict(
                color=theme["bg_card"],
                size=18,
                line=dict(color=theme["text_muted"], width=1.2),
            ),
            text=bubble_labels,
            textfont=dict(color=theme["text_primary"], size=8),
            textposition="middle center",
            showlegend=False,
            hoverinfo="skip",
        )
    )

    layout = plotly_layout(theme, title="", height=height)
    layout["xaxis"] = {"visible": False, "scaleanchor": "y", "scaleratio": 1}
    layout["yaxis"] = {"visible": False}
    layout["margin"] = {"l": 10, "r": 10, "t": 10, "b": 10}
    fig.update_layout(**layout)

    return fig
