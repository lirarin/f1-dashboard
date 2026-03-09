"""Page 4 — Constructors: Era rankings, achievements, and head-to-head comparison."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from src.config.theme import plotly_layout
from src.config.teams import DNF_STATUSES, get_team_color, get_driver_name, get_team_palette
from src.data.loader import load_results, load_laps, race_results, resolve_driver_col, resolve_team_col
from src.components.charts import card, section_header, bar_chart, line_chart, horizontal_bar, pie_chart, build_team_color_map, render_theme_sidebar

st.set_page_config(page_title="Construtores · F1 Insights", page_icon="🏗️", layout="wide")

theme = render_theme_sidebar("theme_constructors")

# ── Data ──
df_results = load_results()
df_laps = load_laps()
df_race = race_results(df_results)

driver_col = resolve_driver_col(df_race)
team_col = resolve_team_col(df_race)

st.markdown("# 🏗️ Construtores")
st.markdown(f'<p style="color:{theme["text_secondary"]}">Classificação e conquistas dos construtores ao longo da era 2022–2025.</p>', unsafe_allow_html=True)
st.markdown("---")

# ═══════════════════════════════════════════
# ROW 1 — ERA RANKING
# ═══════════════════════════════════════════
section_header("CLASSIFICAÇÃO DE CONSTRUTORES DA ERA")

team_totals = df_race.groupby(team_col).agg(
    TotalPoints=("Points", "sum"),
    Races=("Points", "count"),
).reset_index().sort_values("TotalPoints", ascending=False)

wins = df_race[df_race["Position"] == 1.0] if "Position" in df_race.columns else pd.DataFrame()
podiums = df_race[df_race["Position"].isin([1.0, 2.0, 3.0])] if "Position" in df_race.columns else pd.DataFrame()

team_wins = wins.groupby(team_col).size().reset_index(name="Wins") if not wins.empty else pd.DataFrame(columns=[team_col, "Wins"])
team_podiums = podiums.groupby(team_col).size().reset_index(name="Podiums") if not podiums.empty else pd.DataFrame(columns=[team_col, "Podiums"])

team_totals = team_totals.merge(team_wins, on=team_col, how="left").merge(team_podiums, on=team_col, how="left")
team_totals[["Wins", "Podiums"]] = team_totals[["Wins", "Podiums"]].fillna(0).astype(int)
team_totals["Rank"] = range(1, len(team_totals) + 1)

# Top 3 cards
top3 = team_totals.head(3)
cols = st.columns(3)
medals = ["🥇", "🥈", "🥉"]
for i, (_, row) in enumerate(top3.iterrows()):
    with cols[i]:
        card(
            f"{medals[i]} {row[team_col]}",
            f"{row['TotalPoints']:.0f} pts",
            f"{int(row['Wins'])} vitórias · {int(row['Podiums'])} pódios",
            accent=(i == 0),
        )

st.markdown("<br>", unsafe_allow_html=True)

# Full ranking bar chart
fig = horizontal_bar(
    team_totals, names=team_col, values="TotalPoints", theme=theme,
    title="Total de Pontos dos Construtores (2022–2025)", color_col=team_col, height=500,
)
st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 2 — Wins, Podiums, Reliability
# ═══════════════════════════════════════════
section_header("CONQUISTAS")
col1, col2, col3 = st.columns(3)

with col1:
    color_map = {t: get_team_color(t) for t in team_totals[team_col]}
    fig = pie_chart(team_totals[team_totals["Wins"] > 0], names=team_col, values="Wins",
                    theme=theme, title="Distribuição de Vitórias", color_map=color_map, height=350)
    st.plotly_chart(fig, width="stretch")

with col2:
    fig = pie_chart(team_totals[team_totals["Podiums"] > 0], names=team_col, values="Podiums",
                    theme=theme, title="Distribuição de Pódios", color_map=color_map, height=350)
    st.plotly_chart(fig, width="stretch")

with col3:
    # DNF counts
    dnf_mask = df_race["Status"].notna() & ~df_race["Status"].isin(DNF_STATUSES)
    finishes = df_race.groupby(team_col).size()
    dnfs = df_race[dnf_mask].groupby(team_col).size()
    reliability = ((finishes - dnfs.reindex(finishes.index, fill_value=0)) / finishes * 100).reset_index()
    reliability.columns = [team_col, "Reliability"]
    reliability = reliability.sort_values("Reliability", ascending=False)

    fig = horizontal_bar(reliability, names=team_col, values="Reliability", theme=theme,
                         title="Taxa de Chegada (%)", color_col=team_col, height=350)
    st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 3 — Points per season by constructor
# ═══════════════════════════════════════════
section_header("TEMPORADA A TEMPORADA")

pts_per_year = df_race.groupby(["Year", team_col])["Points"].sum().reset_index()
top5_teams = team_totals.head(5)[team_col].tolist()
pts_top5 = pts_per_year[pts_per_year[team_col].isin(top5_teams)]
color_map = build_team_color_map(pts_top5, team_col)

fig = line_chart(pts_top5, x="Year", y="Points", theme=theme,
                 title="Top 5 Construtores — Pontos por Temporada",
                 color=team_col, color_map=color_map, height=420)
fig.update_xaxes(dtick=1)
fig.update_yaxes(title_text="Total de Pontos")
st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 4 — Notable drivers per constructor
# ═══════════════════════════════════════════
section_header("MAIORES PONTUADORES POR CONSTRUTOR")

driver_pts = df_race.groupby([team_col, driver_col])["Points"].sum().reset_index()
driver_pts["DriverName"] = driver_pts[driver_col].apply(get_driver_name)

# Show for top 6 teams
top6_teams = team_totals.head(6)[team_col].tolist()
cols = st.columns(3)
for i, team in enumerate(top6_teams):
    with cols[i % 3]:
        team_drivers = driver_pts[driver_pts[team_col] == team].sort_values("Points", ascending=False).head(4)
        tc = get_team_color(team)

        entries_html = ""
        for _, drv in team_drivers.iterrows():
            entries_html += f'<div style="display:flex;justify-content:space-between;padding:0.3rem 0;border-bottom:1px solid {theme["border"]};">'
            entries_html += f'<span style="font-weight:600;">{drv["DriverName"]}</span>'
            entries_html += f'<span style="color:{tc};font-weight:700;">{drv["Points"]:.0f}</span></div>'

        st.markdown(f"""
        <div class="bento-card" style="margin-bottom:1rem;">
            <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.8rem;">
                <div style="width:4px;height:24px;background:{tc};border-radius:2px;"></div>
                <span style="font-weight:700;font-size:1.05rem;">{team}</span>
            </div>
            {entries_html}
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 5 — Head-to-Head Comparison
# ═══════════════════════════════════════════
section_header("COMPARAÇÃO DE CONSTRUTORES")
st.markdown(f'<p style="color:{theme["text_secondary"]}">Compare dois construtores lado a lado.</p>', unsafe_allow_html=True)

all_teams = sorted(df_race[team_col].dropna().unique())
col_a, col_b = st.columns(2)
with col_a:
    team_a = st.selectbox("Construtor A", all_teams, index=0, key="cmp_a")
with col_b:
    team_b = st.selectbox("Construtor B", all_teams, index=min(1, len(all_teams)-1), key="cmp_b")

def team_stats(team_name):
    """Compute stats dict for a team."""
    t = df_race[df_race[team_col] == team_name]
    total_pts = t["Points"].sum()
    n_wins = len(t[t["Position"] == 1.0]) if "Position" in t.columns else 0
    n_pods = len(t[t["Position"].isin([1.0, 2.0, 3.0])]) if "Position" in t.columns else 0
    n_races = len(t[["Year", "RoundNumber"]].drop_duplicates())
    avg_pos = t["Position"].mean() if "Position" in t.columns else None
    n_dnfs = len(t[t["Status"].notna() & ~t["Status"].isin(DNF_STATUSES)])
    return {
        "Points": total_pts, "Wins": n_wins, "Podiums": n_pods,
        "Races": n_races, "Avg Position": avg_pos, "DNFs": n_dnfs,
    }

stats_a = team_stats(team_a)
stats_b = team_stats(team_b)
color_a = get_team_color(team_a)
color_b = get_team_color(team_b)

# Visual comparison
metrics = ["Points", "Wins", "Podiums", "Races", "Avg Position", "DNFs"]
metric_labels_pt = {
    "Points": "Pontos",
    "Wins": "Vitórias",
    "Podiums": "Pódios",
    "Races": "Corridas",
    "Avg Position": "Posição Média",
    "DNFs": "DNFs",
}
for metric in metrics:
    val_a = stats_a[metric]
    val_b = stats_b[metric]
    if val_a is None or val_b is None:
        continue

    # For avg position and DNFs, lower is better
    lower_is_better = metric in ["Avg Position", "DNFs"]
    a_better = (val_a < val_b) if lower_is_better else (val_a > val_b)
    b_better = not a_better and val_a != val_b

    metric_display = metric_labels_pt.get(metric, metric)
    col1, col2, col3 = st.columns([2, 1, 2])
    with col1:
        fmt = f"{val_a:.1f}" if isinstance(val_a, float) else str(int(val_a))
        highlight = f"font-weight:900;color:{color_a};" if a_better else f"color:{theme['text_secondary']};"
        st.markdown(f'<div style="text-align:right;font-size:1.4rem;{highlight}">{fmt}</div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div style="text-align:center;color:{theme["text_muted"]};font-size:0.85rem;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;padding-top:0.3rem;">{metric_display}</div>', unsafe_allow_html=True)
    with col3:
        fmt = f"{val_b:.1f}" if isinstance(val_b, float) else str(int(val_b))
        highlight = f"font-weight:900;color:{color_b};" if b_better else f"color:{theme['text_secondary']};"
        st.markdown(f'<div style="text-align:left;font-size:1.4rem;{highlight}">{fmt}</div>', unsafe_allow_html=True)

# Points per year comparison
st.markdown("<br>", unsafe_allow_html=True)
cmp_data = pts_per_year[pts_per_year[team_col].isin([team_a, team_b])]
cmp_color_map = {team_a: color_a, team_b: color_b}

fig = bar_chart(cmp_data, x="Year", y="Points", theme=theme,
                title=f"{team_a} vs {team_b} — Pontos por Temporada",
                color=team_col, color_map=cmp_color_map, height=400)
fig.update_xaxes(dtick=1)
fig.update_layout(barmode="group")
st.plotly_chart(fig, width="stretch")
