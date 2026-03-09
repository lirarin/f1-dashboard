"""Reusable Plotly chart builders and Streamlit UI helpers."""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from src.config.theme import get_theme, generate_css, plotly_layout
from src.config.teams import get_team_color


# ── UI Components ──

def render_theme_sidebar(key: str) -> dict:
    """Render the theme toggle radio in the sidebar and return the active theme dict."""
    if "theme_mode" not in st.session_state:
        st.session_state.theme_mode = "dark"
    with st.sidebar:
        mode = st.radio(
            "Theme",
            ["dark", "light"],
            index=0 if st.session_state.theme_mode == "dark" else 1,
            horizontal=True,
            key=key,
        )
    st.session_state.theme_mode = mode
    theme = get_theme(mode)
    st.markdown(generate_css(theme), unsafe_allow_html=True)
    return theme


def card(label: str, value, sub: str = "", accent: bool = False):
    """Render a styled bento-grid stat card."""
    accent_cls = "accent-value" if accent else ""
    st.markdown(f"""
    <div class="bento-card">
        <div class="card-label">{label}</div>
        <div class="card-value {accent_cls}">{value}</div>
        <div class="card-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def section_header(text: str):
    """Render a styled section header."""
    st.markdown(f'<div class="section-header">{text}</div>', unsafe_allow_html=True)


# ── Chart Builders ──

def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    theme: dict,
    title: str = "",
    color: str | None = None,
    color_map: dict | None = None,
    orientation: str = "v",
    height: int = 400,
    text: str | None = None,
) -> go.Figure:
    """Build a styled Plotly bar chart."""
    layout = plotly_layout(theme, title=title, height=height)

    if color and color_map:
        fig = px.bar(df, x=x, y=y, color=color, color_discrete_map=color_map,
                     orientation=orientation, text=text)
    elif color:
        fig = px.bar(df, x=x, y=y, color=color, orientation=orientation, text=text)
    else:
        fig = px.bar(df, x=x, y=y, orientation=orientation, text=text)
        fig.update_traces(marker_color=theme["accent"])

    fig.update_layout(**layout)
    fig.update_traces(textposition="outside") if text else None
    return fig


def line_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    theme: dict,
    title: str = "",
    color: str | None = None,
    color_map: dict | None = None,
    markers: bool = True,
    height: int = 400,
) -> go.Figure:
    """Build a styled Plotly line chart."""
    layout = plotly_layout(theme, title=title, height=height)

    if color and color_map:
        fig = px.line(df, x=x, y=y, color=color, color_discrete_map=color_map, markers=markers)
    elif color:
        fig = px.line(df, x=x, y=y, color=color, markers=markers)
    else:
        fig = px.line(df, x=x, y=y, markers=markers)
        fig.update_traces(line_color=theme["accent"])

    fig.update_layout(**layout)
    return fig


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    theme: dict,
    title: str = "",
    color: str | None = None,
    color_map: dict | None = None,
    size: str | None = None,
    hover_data: list | None = None,
    height: int = 400,
) -> go.Figure:
    """Build a styled Plotly scatter chart."""
    layout = plotly_layout(theme, title=title, height=height)
    fig = px.scatter(df, x=x, y=y, color=color, color_discrete_map=color_map,
                     size=size, hover_data=hover_data)
    fig.update_layout(**layout)
    return fig


def horizontal_bar(
    df: pd.DataFrame,
    names: str,
    values: str,
    theme: dict,
    title: str = "",
    color_col: str | None = None,
    height: int = 400,
) -> go.Figure:
    """Horizontal bar chart — great for rankings."""
    layout = plotly_layout(theme, title=title, height=height)

    if color_col:
        colors = df[color_col].apply(lambda t: get_team_color(t)).tolist()
    else:
        colors = theme["accent"]

    fig = go.Figure(go.Bar(
        x=df[values],
        y=df[names],
        orientation="h",
        marker_color=colors,
        text=df[values],
        textposition="outside",
        textfont=dict(color=theme["text_secondary"], size=12),
    ))
    fig.update_layout(**layout)
    fig.update_yaxes(autorange="reversed")
    return fig


def pie_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    theme: dict,
    title: str = "",
    color_map: dict | None = None,
    height: int = 350,
) -> go.Figure:
    """Styled donut chart."""
    layout = plotly_layout(theme, title=title, height=height)

    colors = None
    if color_map:
        colors = [color_map.get(n, theme["accent"]) for n in df[names]]

    fig = go.Figure(go.Pie(
        labels=df[names],
        values=df[values],
        hole=0.5,
        marker=dict(colors=colors) if colors else None,
        textfont=dict(color=theme["text_primary"], size=12),
    ))
    fig.update_layout(**layout)
    return fig


def build_team_color_map(df: pd.DataFrame, team_col: str = "TeamName") -> dict:
    """Build a {team_name: hex_color} dict from a DataFrame."""
    teams = df[team_col].dropna().unique()
    return {t: get_team_color(t) for t in teams}
