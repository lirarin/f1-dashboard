"""Theme configuration — dark/light modes, Plotly templates, and CSS."""

THEMES = {
    "dark": {
        "name": "F1 Dark",
        "bg_primary": "#0F1117",
        "bg_secondary": "#1A1D29",
        "bg_card": "#1E2130",
        "bg_card_hover": "#262A3D",
        "text_primary": "#FFFFFF",
        "text_secondary": "#A0A4B8",
        "text_muted": "#6B7194",
        "accent": "#E10600",
        "accent_secondary": "#FF2800",
        "border": "#2D3148",
        "success": "#00D26A",
        "warning": "#FFB800",
        "danger": "#E10600",
        "grid_color": "#2D3148",
    },
    "light": {
        "name": "F1 Light",
        "bg_primary": "#F8F9FB",
        "bg_secondary": "#FFFFFF",
        "bg_card": "#FFFFFF",
        "bg_card_hover": "#F0F1F5",
        "text_primary": "#15151E",
        "text_secondary": "#4A4A5A",
        "text_muted": "#8A8A9A",
        "accent": "#E10600",
        "accent_secondary": "#C40500",
        "border": "#E2E4EA",
        "success": "#00A854",
        "warning": "#D4990A",
        "danger": "#D40500",
        "grid_color": "#E2E4EA",
    },
}


def get_theme(mode: str = "dark") -> dict:
    return THEMES.get(mode, THEMES["dark"])


def plotly_layout(theme: dict, title: str = "", height: int = 400) -> dict:
    """Return a base Plotly layout dict styled to the active theme."""
    return dict(
        title=dict(
            text=title,
            font=dict(
                family="Titillium Web, sans-serif", size=18, color=theme["text_primary"]
            ),
            x=0.0,
            xanchor="left",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Titillium Web, sans-serif", size=13, color=theme["text_secondary"]
        ),
        height=height,
        margin=dict(l=50, r=20, t=50, b=50),
        xaxis=dict(
            gridcolor=theme["grid_color"],
            zerolinecolor=theme["grid_color"],
            tickfont=dict(color=theme["text_secondary"]),
        ),
        yaxis=dict(
            gridcolor=theme["grid_color"],
            zerolinecolor=theme["grid_color"],
            tickfont=dict(color=theme["text_secondary"]),
        ),
        legend=dict(
            font=dict(color=theme["text_secondary"], size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=theme["bg_card"],
            font_color=theme["text_primary"],
            font_size=13,
            font_family="Titillium Web, sans-serif",
        ),
    )


def generate_css(theme: dict) -> str:
    """Generate dynamic CSS for the current theme."""
    return f"""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Titillium+Web:wght@300;400;600;700;900&display=swap');

        /* ── Global ── */
        html, body, [class*="stApp"] {{
            font-family: 'Titillium Web', sans-serif !important;
            background-color: {theme["bg_primary"]} !important;
            color: {theme["text_primary"]} !important;
        }}

        h1, h2, h3, h4, h5, h6, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
            font-family: 'Titillium Web', sans-serif !important;
            font-weight: 700 !important;
            color: {theme["text_primary"]} !important;
        }}

        p, span, li, td, th, label, .stMarkdown {{
            font-family: 'Titillium Web', sans-serif !important;
        }}

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {{
            background-color: {theme["bg_secondary"]} !important;
            border-right: 1px solid {theme["border"]} !important;
        }}

        [data-testid="stSidebar"] .stMarkdown {{
            color: {theme["text_primary"]} !important;
        }}

        [data-testid="stSidebarNav"] span {{
            color: {theme["text_primary"]} !important;
        }}

        [data-testid="stSidebarNavLink"]:hover span {{
            color: {theme["accent"]} !important;
        }}

        [data-testid="stSidebar"] .stRadio label p,
        [data-testid="stSidebar"] .stRadio > label {{
            color: {theme["text_primary"]} !important;
        }}

        /* ── Bento Card ── */
        .bento-card {{
            background-color: {theme["bg_card"]};
            border: 1px solid {theme["border"]};
            border-radius: 16px;
            padding: 1.5rem;
            transition: all 0.2s ease;
        }}

        .bento-card:hover {{
            background-color: {theme["bg_card_hover"]};
            border-color: {theme["accent"]};
        }}

        .bento-card .card-label {{
            font-size: 0.8rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: {theme["text_muted"]};
            margin-bottom: 0.3rem;
        }}

        .bento-card .card-value {{
            font-size: 2rem;
            font-weight: 900;
            color: {theme["text_primary"]};
            line-height: 1.1;
        }}

        .bento-card .card-sub {{
            font-size: 0.85rem;
            color: {theme["text_secondary"]};
            margin-top: 0.3rem;
        }}

        .accent-value {{
            color: {theme["accent"]} !important;
        }}

        /* ── Metric overrides ── */
        [data-testid="stMetric"] {{
            background-color: {theme["bg_card"]};
            border: 1px solid {theme["border"]};
            border-radius: 16px;
            padding: 1rem 1.2rem;
        }}

        [data-testid="stMetricLabel"] {{
            font-weight: 600 !important;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {theme["text_muted"]} !important;
        }}

        [data-testid="stMetricValue"] {{
            font-weight: 900 !important;
            color: {theme["text_primary"]} !important;
        }}

        /* ── Selectbox / Inputs ── */
        .stSelectbox > div > div {{
            background-color: {theme["bg_card"]} !important;
            border-color: {theme["border"]} !important;
            color: {theme["text_primary"]} !important;
        }}

        /* ── Tabs ── */
        .stTabs [data-baseweb="tab"] {{
            font-family: 'Titillium Web', sans-serif !important;
            font-weight: 600 !important;
            color: {theme["text_secondary"]} !important;
        }}

        .stTabs [aria-selected="true"] {{
            color: {theme["accent"]} !important;
            border-bottom-color: {theme["accent"]} !important;
        }}

        /* ── Dividers ── */
        hr {{
            border-color: {theme["border"]} !important;
        }}

        /* ── Section header ── */
        .section-header {{
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: {theme["accent"]};
            margin-bottom: 0.5rem;
            padding-bottom: 0.3rem;
            border-bottom: 2px solid {theme["accent"]};
            display: inline-block;
        }}

        /* ── Scrollbar ── */
        ::-webkit-scrollbar {{
            width: 6px;
        }}
        ::-webkit-scrollbar-track {{
            background: {theme["bg_primary"]};
        }}
        ::-webkit-scrollbar-thumb {{
            background: {theme["border"]};
            border-radius: 3px;
        }}
    </style>
    """
