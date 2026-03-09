"""Page 3 — Driver Performance: Individual driver deep dives."""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from src.config.theme import plotly_layout
from src.config.teams import COMPOUND_COLORS, DNF_STATUSES, get_team_color, get_driver_name, DRIVER_ABBREVIATIONS
from src.data.loader import load_results, load_laps, race_results, quali_results, get_events_for_year, resolve_driver_col, resolve_team_col
from src.components.charts import card, section_header, bar_chart, line_chart, scatter_chart, horizontal_bar, build_team_color_map, render_theme_sidebar

st.set_page_config(page_title="Desempenho dos Pilotos · F1 Insights", page_icon="🏎️", layout="wide")

theme = render_theme_sidebar("theme_driver")

# ── Data ──
df_results = load_results()
df_laps = load_laps()
df_race = race_results(df_results)
df_quali = quali_results(df_results)

driver_col = resolve_driver_col(df_race)
team_col = resolve_team_col(df_race)

st.markdown("# 🏎️ Desempenho dos Pilotos")

# ── Driver selector ──
all_drivers = sorted(df_race[driver_col].dropna().unique())
driver_options = {f"{get_driver_name(d)} ({d})": d for d in all_drivers}

with st.sidebar:
    st.markdown("---")
    st.markdown("### Escolha o Piloto")
    selected_label = st.selectbox("Piloto", list(driver_options.keys()), key="driver_sel")
    selected_driver = driver_options[selected_label]

driver_name = get_driver_name(selected_driver)
driver_races = df_race[df_race[driver_col] == selected_driver].copy()
driver_laps = df_laps[df_laps["Driver"] == selected_driver] if "Driver" in df_laps.columns else df_laps[df_laps[driver_col] == selected_driver]

# Get driver's team (most recent)
driver_team = driver_races.sort_values(["Year", "RoundNumber"]).iloc[-1][team_col] if not driver_races.empty else "Unknown"
team_color = get_team_color(driver_team)

st.markdown(f'<p style="color:{theme["text_secondary"]}; font-size:1.1rem;">{driver_name} · <span style="color:{team_color}; font-weight:700;">{driver_team}</span></p>', unsafe_allow_html=True)
st.markdown("---")

# ═══════════════════════════════════════════
# ROW 1 — Career stat cards
# ═══════════════════════════════════════════
section_header("ESTATÍSTICAS DE CARREIRA (2022–2025)")

total_points = driver_races["Points"].sum() if "Points" in driver_races.columns else 0
total_wins = len(driver_races[driver_races["Position"] == 1.0]) if "Position" in driver_races.columns else 0
total_podiums = len(driver_races[driver_races["Position"].isin([1.0, 2.0, 3.0])]) if "Position" in driver_races.columns else 0
total_starts = len(driver_races)
avg_finish = driver_races["Position"].mean() if "Position" in driver_races.columns else 0

dnf_mask = driver_races["Status"].notna() & ~driver_races["Status"].isin(DNF_STATUSES)
total_dnfs = dnf_mask.sum()

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1:
    card("Total de Pontos", f"{total_points:.0f}", f"em {total_starts} corridas", accent=True)
with c2:
    card("Vitórias", total_wins, f"{total_wins/max(total_starts,1)*100:.0f}% taxa de vitórias")
with c3:
    card("Pódios", total_podiums, f"{total_podiums/max(total_starts,1)*100:.0f}% taxa de pódios")
with c4:
    card("Posição Média", f"P{avg_finish:.1f}", "em todas as corridas")
with c5:
    card("DNFs", total_dnfs, f"{total_dnfs/max(total_starts,1)*100:.0f}% taxa")
with c6:
    best_finish = int(driver_races["Position"].min()) if "Position" in driver_races.columns and not driver_races["Position"].isna().all() else "N/A"
    card("Melhor Resultado", f"P{best_finish}", "melhor em uma única corrida")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 2 — Points per race + Position gains
# ═══════════════════════════════════════════
section_header("DESEMPENHO EM CORRIDA")
col_left, col_right = st.columns(2)

with col_left:
    pts_race = driver_races.sort_values(["Year", "RoundNumber"]).copy()
    pts_race["RaceLabel"] = pts_race["Year"].astype(str) + " R" + pts_race["RoundNumber"].astype(str)
    pts_race["RaceIdx"] = range(len(pts_race))

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=pts_race["RaceIdx"], y=pts_race["Points"],
        marker_color=team_color,
        hovertext=pts_race["RaceLabel"] + "<br>" + pts_race["EventName"],
        hoverinfo="text+y",
    ))
    layout = plotly_layout(theme, title="Pontos por Corrida", height=400)
    fig.update_layout(**layout)
    fig.update_xaxes(title_text="Corrida (cronológica)", showticklabels=False)
    fig.update_yaxes(title_text="Pontos")
    st.plotly_chart(fig, width="stretch")

with col_right:
    # Position gains: GridPosition vs Position
    if "GridPosition" in driver_races.columns and "Position" in driver_races.columns:
        gains = driver_races.dropna(subset=["GridPosition", "Position"]).copy()
        gains["Gain"] = gains["GridPosition"] - gains["Position"]
        gains["RaceLabel"] = gains["Year"].astype(str) + " " + gains["EventName"]
        gains = gains.sort_values(["Year", "RoundNumber"])
        gains["RaceIdx"] = range(len(gains))

        colors = [theme["success"] if g > 0 else (theme["danger"] if g < 0 else theme["text_muted"]) for g in gains["Gain"]]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=gains["RaceIdx"], y=gains["Gain"],
            marker_color=colors,
            hovertext=gains["RaceLabel"] + "<br>Ganho: " + gains["Gain"].astype(str),
            hoverinfo="text",
        ))
        layout = plotly_layout(theme, title="Ganho de Posições (Grid → Chegada)", height=400)
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="Corrida (cronológica)", showticklabels=False)
        fig.update_yaxes(title_text="Posições Ganhas")
        fig.update_layout(shapes=[dict(
            type="line", x0=-0.5, x1=len(gains)-0.5, y0=0, y1=0,
            line=dict(color=theme["text_muted"], width=1, dash="dash"),
        )])
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Dados de posição no grid não disponíveis.")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 3 — Best / Worst circuits
# ═══════════════════════════════════════════
section_header("AFINIDADE COM CIRCUITOS")
col_left, col_right = st.columns(2)

circuit_stats = driver_races.groupby("EventName").agg(
    AvgPos=("Position", "mean"),
    TotalPts=("Points", "sum"),
    Races=("Position", "count"),
).reset_index()

with col_left:
    best = circuit_stats.sort_values("AvgPos").head(8).copy()
    best["AvgPosStr"] = best["AvgPos"].apply(lambda x: f"P{x:.1f}")
    fig = horizontal_bar(best, names="EventName", values="TotalPts", theme=theme,
                         title="Melhores Circuitos (por pontos)", height=380)
    st.plotly_chart(fig, width="stretch")

with col_right:
    worst = circuit_stats.sort_values("AvgPos", ascending=False).head(8).copy()
    worst["AvgPos"] = worst["AvgPos"].round(2)
    fig = horizontal_bar(worst, names="EventName", values="AvgPos", theme=theme,
                         title="Piores Circuitos (por posição média)", height=380)
    fig.update_xaxes(title_text="Posição Média de Chegada")
    st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 4 — Teammate comparison
# ═══════════════════════════════════════════
section_header("DIFERENÇA PARA O COMPANHEIRO")

# Find teammates (same team, same race, different driver)
teammates = df_race.merge(
    driver_races[["Year", "RoundNumber", team_col, driver_col, "Position", "Points"]],
    on=["Year", "RoundNumber", team_col],
    suffixes=("_tm", "_drv"),
)
teammates = teammates[teammates[f"{driver_col}_tm"] != teammates[f"{driver_col}_drv"]]

if not teammates.empty:
    teammate_col = f"{driver_col}_tm"
    teammates["PositionGap"] = teammates["Position_tm"] - teammates["Position_drv"]
    teammates["PointsGap"] = teammates["Points_drv"] - teammates["Points_tm"]

    tm_summary = teammates.groupby(teammate_col).agg(
        AvgPosGap=("PositionGap", "mean"),
        TotalPointsGap=("PointsGap", "sum"),
        Races=("PositionGap", "count"),
    ).reset_index()
    tm_summary["TeammateName"] = tm_summary[teammate_col].apply(get_driver_name)

    col_left, col_right = st.columns(2)

    with col_left:
        fig = go.Figure()
        for _, row in tm_summary.iterrows():
            color = theme["success"] if row["AvgPosGap"] > 0 else theme["danger"]
            fig.add_trace(go.Bar(
                x=[row["AvgPosGap"]], y=[row["TeammateName"]],
                orientation="h", marker_color=color, name=row["TeammateName"],
                text=f"{row['AvgPosGap']:+.1f}", textposition="outside",
                showlegend=False,
            ))
        layout = plotly_layout(theme, title=f"Diferença Média de Posição vs Companheiros", height=300)
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="← Piloto pior | Piloto melhor →")
        st.plotly_chart(fig, width="stretch")

    with col_right:
        fig = go.Figure()
        for _, row in tm_summary.iterrows():
            color = theme["success"] if row["TotalPointsGap"] > 0 else theme["danger"]
            fig.add_trace(go.Bar(
                x=[row["TotalPointsGap"]], y=[row["TeammateName"]],
                orientation="h", marker_color=color, name=row["TeammateName"],
                text=f"{row['TotalPointsGap']:+.0f}", textposition="outside",
                showlegend=False,
            ))
        layout = plotly_layout(theme, title=f"Diferença de Pontos vs Companheiros", height=300)
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="← Companheiro à frente | Piloto à frente →")
        st.plotly_chart(fig, width="stretch")
else:
    st.info("Dados do companheiro de equipe não disponíveis.")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 5 — Individual Race Deep-Dive
# ═══════════════════════════════════════════
section_header("ANÁLISE DE CORRIDA")
st.markdown(f'<p style="color:{theme["text_secondary"]}">Selecione uma corrida específica para ver o desempenho volta a volta.</p>', unsafe_allow_html=True)

col_y, col_r = st.columns(2)
with col_y:
    year_sel = st.selectbox("Ano", sorted(driver_races["Year"].unique(), reverse=True), key="dd_year")
with col_r:
    events = get_events_for_year(driver_races, year_sel)
    event_sel = st.selectbox("Grande Prêmio", events["EventName"].tolist(), key="dd_event")

# Filter laps
drv_col_laps = "Driver" if "Driver" in df_laps.columns else driver_col
race_laps_drv = df_laps[
    (df_laps[drv_col_laps] == selected_driver) &
    (df_laps["Year"] == year_sel) &
    (df_laps["EventName"] == event_sel) &
    (df_laps["SessionType"] == "R")
].copy()

if not race_laps_drv.empty and "LapTime" in race_laps_drv.columns:
    race_laps_drv = race_laps_drv.dropna(subset=["LapTime"])
    race_laps_drv = race_laps_drv[race_laps_drv["LapTime"] > 0]
    race_laps_drv = race_laps_drv.sort_values("LapNumber")

    col_left, col_right = st.columns(2)

    with col_left:
        fig = go.Figure()

        if "Compound" in race_laps_drv.columns:
            marker_colors = [
                COMPOUND_COLORS.get(c, team_color)
                for c in race_laps_drv["Compound"].fillna("UNKNOWN")
            ]
            # Single continuous line with per-lap marker colors
            fig.add_trace(go.Scatter(
                x=race_laps_drv["LapNumber"],
                y=race_laps_drv["LapTime"],
                mode="lines+markers",
                showlegend=False,
                line=dict(color=theme["border"], width=1.5),
                marker=dict(color=marker_colors, size=8,
                            line=dict(width=1, color=theme["bg_card"])),
                hovertemplate="Volta %{x} — %{y:.3f}s<extra></extra>",
            ))
            # Dummy traces for compound legend
            for compound in race_laps_drv["Compound"].dropna().unique():
                fig.add_trace(go.Scatter(
                    x=[None], y=[None], mode="markers",
                    name=compound,
                    marker=dict(color=COMPOUND_COLORS.get(compound, team_color), size=8),
                ))
        else:
            fig.add_trace(go.Scatter(
                x=race_laps_drv["LapNumber"],
                y=race_laps_drv["LapTime"],
                mode="markers+lines",
                marker=dict(color=team_color, size=6),
                line=dict(color=team_color, width=2),
            ))

        layout = plotly_layout(theme, title="Tempos de Volta", height=400)
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="Volta")
        fig.update_yaxes(title_text="Tempo de Volta (s)")
        st.plotly_chart(fig, width="stretch")

    with col_right:
        if "Position" in race_laps_drv.columns:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=race_laps_drv["LapNumber"],
                y=race_laps_drv["Position"],
                mode="lines+markers",
                marker=dict(color=team_color, size=6),
                line=dict(color=team_color, width=2),
                fill="tozeroy",
                fillcolor=f"rgba({int(team_color[1:3],16)},{int(team_color[3:5],16)},{int(team_color[5:7],16)},0.1)",
            ))
            layout = plotly_layout(theme, title="Posição ao Longo da Corrida", height=400)
            fig.update_layout(**layout)
            fig.update_xaxes(title_text="Volta")
            fig.update_yaxes(title_text="Posição", autorange="reversed", dtick=1)
            st.plotly_chart(fig, width="stretch")

    # Race summary
    fastest_lap = race_laps_drv["LapTime"].min()
    avg_lap = race_laps_drv["LapTime"].mean()
    total_laps = len(race_laps_drv)

    c1, c2, c3 = st.columns(3)
    with c1:
        card("Volta Mais Rápida", f"{int(fastest_lap//60)}:{fastest_lap%60:06.3f}", "melhor tempo pessoal nesta corrida", accent=True)
    with c2:
        card("Volta Média", f"{int(avg_lap//60)}:{avg_lap%60:06.3f}", "tempo médio por volta")
    with c3:
        card("Voltas Completadas", total_laps, f"{year_sel} {event_sel}")
else:
    st.info("Dados de volta não disponíveis para esta corrida.")
