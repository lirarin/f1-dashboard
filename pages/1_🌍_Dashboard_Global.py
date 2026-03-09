"""Page 2 — Global Dashboard: Bento grid with era-wide stats and charts."""

import os

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config.teams import DNF_STATUSES, get_driver_name, get_team_color
from src.config.theme import plotly_layout
from src.components.charts import (
    bar_chart,
    build_team_color_map,
    card,
    horizontal_bar,
    line_chart,
    pie_chart,
    render_theme_sidebar,
    section_header,
)
from src.data.loader import (
    load_laps,
    load_results,
    race_results,
    resolve_driver_col,
    resolve_team_col,
)

st.set_page_config(
    page_title="Painel Global · F1 Insights", page_icon="🌍", layout="wide"
)

theme = render_theme_sidebar("theme_global")

# ── Load Data ──
df_results = load_results()
df_laps = load_laps()
df_race = race_results(df_results)

st.markdown("# 🌍 Painel Global")
st.markdown(
    f'<p style="color:{theme["text_secondary"]}">A era de efeito solo em destaque — 2022 a 2025.</p>',
    unsafe_allow_html=True,
)
st.markdown("---")

# ═══════════════════════════════════════════
# ROW 1 — Key stat cards (bento)
# ═══════════════════════════════════════════
section_header("DESTAQUES DA ERA")

driver_col = resolve_driver_col(df_race)
team_col = resolve_team_col(df_race)

# Most wins
wins = (
    df_race[df_race["Position"] == 1.0]
    if "Position" in df_race.columns
    else pd.DataFrame()
)
win_counts = wins[driver_col].value_counts()
top_winner = win_counts.index[0] if len(win_counts) > 0 else "N/A"
top_wins = win_counts.iloc[0] if len(win_counts) > 0 else 0

# Most podiums
podiums = (
    df_race[df_race["Position"].isin([1.0, 2.0, 3.0])]
    if "Position" in df_race.columns
    else pd.DataFrame()
)
podium_counts = (
    podiums[driver_col].value_counts() if not podiums.empty else pd.Series(dtype=int)
)
top_podium_driver = podium_counts.index[0] if len(podium_counts) > 0 else "N/A"
top_podiums = podium_counts.iloc[0] if len(podium_counts) > 0 else 0

# Most consistent (lowest average position in races)
avg_pos = df_race.groupby(driver_col)["Position"].mean().dropna().sort_values()
# Require minimum races
race_counts = df_race.groupby(driver_col).size()
qualified_drivers = race_counts[race_counts >= 20].index
avg_pos_qualified = avg_pos[avg_pos.index.isin(qualified_drivers)]
most_consistent = avg_pos_qualified.index[0] if len(avg_pos_qualified) > 0 else "N/A"
most_consistent_avg = (
    f"{avg_pos_qualified.iloc[0]:.1f}" if len(avg_pos_qualified) > 0 else "N/A"
)

# Most DNFs (least reliable)
dnf_mask = df_race["Status"].notna() & ~df_race["Status"].isin(DNF_STATUSES)
dnfs_by_team = df_race[dnf_mask].groupby(team_col).size().sort_values(ascending=False)

# Best reliability
finishes = df_race.groupby(team_col).size()
dnf_counts = df_race[dnf_mask].groupby(team_col).size()
reliability = (
    (finishes - dnf_counts.reindex(finishes.index, fill_value=0)) / finishes * 100
).sort_values(ascending=False)
most_reliable = reliability.index[0] if len(reliability) > 0 else "N/A"
most_reliable_pct = f"{reliability.iloc[0]:.1f}%" if len(reliability) > 0 else "N/A"

# Total races
total_races = df_race[["Year", "RoundNumber"]].drop_duplicates().shape[0]

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    card("Mais Vitórias", top_wins, get_driver_name(top_winner), accent=True)
with c2:
    card("Mais Pódios", top_podiums, get_driver_name(top_podium_driver))
with c3:
    card("Mais Consistente", f"P{most_consistent_avg}", get_driver_name(most_consistent))
with c4:
    card("Equipe Mais Confiável", most_reliable_pct, most_reliable)
with c5:
    card("Total de Corridas", total_races, "2022 — 2025")

st.markdown("<br>", unsafe_allow_html=True)

# ── Car highlight cards (one per season) ──
for year in [2022, 2023, 2024, 2025]:
    year_data = df_race[df_race["Year"] == year]

    if not year_data.empty:
        drv_pts = year_data.groupby(driver_col)["Points"].sum()
        champion = drv_pts.idxmax()
        champion_name = get_driver_name(champion)
        champion_pts_val = int(drv_pts.max())

        champion_team = year_data[year_data[driver_col] == champion][team_col].iloc[-1]
        tc = get_team_color(champion_team)

        champ_races = year_data[year_data[driver_col] == champion]
        rounds = year_data[["RoundNumber"]].drop_duplicates().shape[0]
        champ_wins = (
            int((champ_races["Position"] == 1.0).sum())
            if "Position" in champ_races.columns
            else 0
        )
        champ_podiums = (
            int(champ_races["Position"].isin([1.0, 2.0, 3.0]).sum())
            if "Position" in champ_races.columns
            else 0
        )
        champ_dnfs = int(
            (
                champ_races["Status"].notna()
                & ~champ_races["Status"].isin(DNF_STATUSES)
            ).sum()
        )
        champ_avg_pos = (
            champ_races["Position"].mean()
            if "Position" in champ_races.columns
            else None
        )
        avg_pos_str = f"P{champ_avg_pos:.1f}" if champ_avg_pos is not None else "—"

        # Fastest laps from laps data
        year_laps = df_laps[(df_laps["Year"] == year) & (df_laps["SessionType"] == "R")]
        drv_col_laps = resolve_driver_col(year_laps)
        champ_laps = year_laps[year_laps[drv_col_laps] == champion]
        if not champ_laps.empty and "LapTime" in champ_laps.columns:
            valid = champ_laps.dropna(subset=["LapTime"])
            valid = valid[valid["LapTime"] > 0]
            if not valid.empty:
                best_row = valid.loc[valid["LapTime"].idxmin()]
                best_lap_s = best_row["LapTime"]
                best_lap_str = f"{int(best_lap_s // 60)}:{best_lap_s % 60:06.3f}"
                best_lap_track = best_row.get("EventName", "")
            else:
                best_lap_str = "—"
                best_lap_track = ""
        else:
            best_lap_str = "—"
            best_lap_track = ""
    else:
        champion_name = "TBD"
        champion_pts_val = "—"
        champion_team = "TBD"
        tc = theme["border"]
        rounds = "—"
        champ_wins = champ_podiums = champ_dnfs = "—"
        avg_pos_str = best_lap_str = "—"
        best_lap_track = ""

    # Try .png first, then .jpg
    if os.path.exists(f"static/cars/{year}.png"):
        img_path = f"app/static/cars/{year}.png"
    elif os.path.exists(f"static/cars/{year}.jpg"):
        img_path = f"app/static/cars/{year}.jpg"
    else:
        img_path = None

    with st.container():
        img_html = (
            f'<img src="{img_path}" style="width:100%; height:180px; object-fit:contain; object-position:center; display:block; filter:drop-shadow(0 4px 24px {tc}80);" />'
            if img_path
            else f'<div style="height:180px; display:flex; align-items:center; justify-content:center; color:{theme["text_muted"]}; font-size:0.85rem;">Sem imagem</div>'
        )

        def stat_pill(label, value, color):
            return (
                f'<div style="display:flex;flex-direction:column;align-items:center;'
                f"background:{color}18;border:1px solid {color}40;border-radius:10px;"
                f'padding:0.35rem 0.7rem;min-width:56px;">'
                f'<span style="font-size:1.1rem;font-weight:900;color:{color};line-height:1.1;">{value}</span>'
                f'<span style="font-size:0.6rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:{theme["text_muted"]};margin-top:0.15rem;">{label}</span>'
                f"</div>"
            )

        pills = (
            stat_pill("Vitórias", champ_wins, tc)
            + stat_pill("Pódios", champ_podiums, theme["success"])
            + stat_pill("DNFs", champ_dnfs, theme["danger"])
            + stat_pill("Pos. Média", avg_pos_str, theme["text_secondary"])
        )

        st.markdown(
            f'<div style="background:linear-gradient(105deg,{tc}28 0%,{tc}10 40%,transparent 65%),{theme["bg_card"]};border:1px solid {tc}55;border-left:4px solid {tc};border-radius:16px;overflow:hidden;display:flex;align-items:center;margin-bottom:0.75rem;position:relative;">'
            f'<div style="position:absolute;left:0;top:0;width:50%;height:100%;background:radial-gradient(ellipse at 40% 50%,{tc}22 0%,transparent 70%);pointer-events:none;"></div>'
            f'<div style="flex:0 0 60%;padding:1rem 0 1rem 1rem;position:relative;">{img_html}</div>'
            f'<div style="width:1px;align-self:stretch;background:linear-gradient(to bottom,transparent,{tc}55,transparent);margin:1rem 0;"></div>'
            f'<div style="flex:1;padding:1.2rem 1.4rem;">'
            f'<div style="display:flex;align-items:baseline;gap:0.6rem;">'
            f'<div style="font-size:2.8rem;font-weight:900;color:{tc};line-height:1;letter-spacing:-0.02em;">{year}</div>'
            f'<div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:{theme["text_muted"]};">{champion_pts_val} pts &nbsp;·&nbsp; {rounds} corridas</div>'
            f"</div>"
            f'<div style="margin-top:0.4rem;">'
            f'<div style="font-size:0.65rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:{theme["text_muted"]};">Campeão dos Pilotos</div>'
            f'<div style="font-size:1.3rem;font-weight:700;color:{theme["text_primary"]};margin-top:0.1rem;">{champion_name}</div>'
            f'<div style="display:flex;align-items:center;gap:0.4rem;margin-top:0.2rem;">'
            f'<div style="width:3px;height:12px;background:{tc};border-radius:2px;"></div>'
            f'<span style="font-size:0.85rem;font-weight:600;color:{theme["text_secondary"]};">{champion_team}</span>'
            f"</div>"
            f"</div>"
            f'<div style="display:flex;gap:0.5rem;margin-top:0.8rem;flex-wrap:wrap;">{pills}</div>'
            f'<div style="margin-top:0.7rem;font-size:0.75rem;color:{theme["text_muted"]};">'
            f'Melhor volta &nbsp;<span style="color:{theme["text_secondary"]};font-weight:600;">{best_lap_str}</span>'
            + (
                f'&nbsp;·&nbsp;<span style="color:{theme["text_muted"]};">{best_lap_track}</span>'
                if best_lap_track
                else ""
            )
            + f"</div>"
            f"</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 2 — Wins & Points (refactored)
# ═══════════════════════════════════════════
section_header("VITÓRIAS & PONTOS")

driver_teams = df_race.drop_duplicates(subset=[driver_col], keep="last")[
    [driver_col, team_col]
]

# ── Row 2a: Top winners + Pole-to-win rate ──
col_left, col_right = st.columns(2)

with col_left:
    top_n = 10
    top_winners = win_counts.head(top_n).reset_index()
    top_winners.columns = [driver_col, "Wins"]
    top_winners["DriverName"] = top_winners[driver_col].apply(get_driver_name)
    top_winners = top_winners.merge(driver_teams, on=driver_col, how="left")

    fig = horizontal_bar(
        top_winners, names="DriverName", values="Wins", theme=theme,
        title=f"Top {top_n} Vencedores de Corridas (2022–2025)", color_col=team_col, height=420,
    )
    st.plotly_chart(fig, width="stretch")

with col_right:
    if "GridPosition" in df_race.columns and "Position" in df_race.columns:
        poles = df_race[df_race["GridPosition"] == 1.0]
        pole_counts = poles.groupby(driver_col).size().reset_index(name="Poles")
        pole_wins = poles[poles["Position"] == 1.0].groupby(driver_col).size().reset_index(name="PoleWins")
        p2w = pole_counts.merge(pole_wins, on=driver_col, how="left").fillna(0)
        p2w["PoleWins"] = p2w["PoleWins"].astype(int)
        p2w["Rate"] = (p2w["PoleWins"] / p2w["Poles"] * 100).round(1)
        p2w = p2w[p2w["Poles"] >= 3].sort_values("Rate", ascending=False).head(12)
        p2w = p2w.merge(driver_teams, on=driver_col, how="left")
        p2w["DriverName"] = p2w[driver_col].apply(get_driver_name)
        p2w["Label"] = p2w["DriverName"] + "  (" + p2w["PoleWins"].astype(str) + "/" + p2w["Poles"].astype(str) + ")"

        fig = horizontal_bar(
            p2w, names="Label", values="Rate", theme=theme,
            title="Conversão Pole-para-Vitória % (mín. 3 poles)", color_col=team_col, height=420,
        )
        fig.update_xaxes(title_text="Taxa de Conversão (%)", range=[0, 105])
        st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 2b: Win streaks + Season champion points ──
col_left, col_right = st.columns(2)

with col_left:
    race_order = df_race.sort_values(["Year", "RoundNumber"]).drop_duplicates(
        subset=["Year", "RoundNumber", driver_col]
    )
    if "Position" in race_order.columns:
        streaks = []
        for drv in race_order[driver_col].unique():
            drv_results = race_order[race_order[driver_col] == drv]["Position"].tolist()
            best, cur = 0, 0
            for pos in drv_results:
                cur = cur + 1 if pos == 1.0 else 0
                best = max(best, cur)
            if best >= 2:
                streaks.append({driver_col: drv, "Streak": best})

        streak_df = pd.DataFrame(streaks).sort_values("Streak", ascending=False).head(10)
        streak_df = streak_df.merge(driver_teams, on=driver_col, how="left")
        streak_df["DriverName"] = streak_df[driver_col].apply(get_driver_name)

        fig = horizontal_bar(
            streak_df, names="DriverName", values="Streak", theme=theme,
            title="Maiores Sequências de Vitórias (era)", color_col=team_col, height=420,
        )
        fig.update_xaxes(title_text="Vitórias Consecutivas", dtick=1)
        st.plotly_chart(fig, width="stretch")

with col_right:
    if "Points" in df_race.columns:
        pts = df_race.groupby(["Year", driver_col])["Points"].sum().reset_index()
        champions = pts.loc[pts.groupby("Year")["Points"].idxmax()].copy()
        champions["DriverName"] = champions[driver_col].apply(get_driver_name)
        champions_team = champions.merge(driver_teams, on=driver_col, how="left")

        color_map = build_team_color_map(champions_team, team_col)
        fig = bar_chart(
            champions_team, x="Year", y="Points", theme=theme,
            title="Pontos do Campeão da Temporada", color=team_col,
            color_map=color_map, text="DriverName", height=420,
        )
        fig.update_xaxes(dtick=1)
        st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 3 — Constructors Overview
# ═══════════════════════════════════════════
section_header("VISÃO GERAL DOS CONSTRUTORES")

# Precompute constructor points for reuse
constructor_pts = df_race.groupby(["Year", team_col])["Points"].sum().reset_index()
con_gap_rows = []
for yr in sorted(constructor_pts["Year"].unique()):
    yr_con = constructor_pts[constructor_pts["Year"] == yr].sort_values("Points", ascending=False)
    if len(yr_con) >= 2:
        p1, p2 = yr_con.iloc[0], yr_con.iloc[1]
        con_gap_rows.append({
            "Year": yr,
            "P1Team": p1[team_col], "P1Pts": int(p1["Points"]),
            "P2Team": p2[team_col], "P2Pts": int(p2["Points"]),
            "Gap": int(p1["Points"] - p2["Points"]),
        })
con_gap_df = pd.DataFrame(con_gap_rows)

col_left, col_right = st.columns(2)

with col_left:
    team_wins = (
        wins.groupby(team_col).size().reset_index(name="Wins").sort_values("Wins", ascending=False)
    )
    color_map = {t: get_team_color(t) for t in team_wins[team_col]}
    fig = pie_chart(
        team_wins, names=team_col, values="Wins", theme=theme,
        title="Participação nas Vitórias por Construtor", color_map=color_map, height=420,
    )
    st.plotly_chart(fig, width="stretch")

with col_right:
    dnf_top = dnfs_by_team.head(10).reset_index()
    dnf_top.columns = [team_col, "DNFs"]
    fig = horizontal_bar(
        dnf_top, names=team_col, values="DNFs", theme=theme,
        title="DNFs por Construtor", color_col=team_col, height=420,
    )
    st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# Constructors P1 vs P2 (full width)
if not con_gap_df.empty:
    fig = go.Figure()
    for _, row in con_gap_df.iterrows():
        c1 = get_team_color(row["P1Team"])
        c2 = get_team_color(row["P2Team"])
        fig.add_trace(go.Bar(x=[row["Year"]], y=[row["P1Pts"]], name=row["P1Team"],
                             marker_color=c1, showlegend=False,
                             text=row["P1Team"], textposition="inside"))
        fig.add_trace(go.Bar(x=[row["Year"]], y=[row["P2Pts"]], name=row["P2Team"],
                             marker_color=c2, showlegend=False,
                             text=row["P2Team"], textposition="inside"))
    layout = plotly_layout(theme, title="Campeonato de Construtores — P1 vs P2 no Final da Temporada", height=380)
    fig.update_layout(**layout, barmode="group")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title_text="Pontos")
    st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 4 — Speed & Circuits
# ═══════════════════════════════════════════
section_header("VELOCIDADE & CIRCUITOS")

race_laps = df_laps[df_laps["SessionType"] == "R"].copy()

if "LapTime" in race_laps.columns:
    race_laps = race_laps.dropna(subset=["LapTime"])
    race_laps = race_laps[race_laps["LapTime"] > 0]
    drv_col_laps = "Driver" if "Driver" in race_laps.columns else driver_col

    fastest_per_circuit = (
        race_laps.sort_values("LapTime").groupby("EventName").first().reset_index()
    )
    fastest_per_circuit["LapTimeStr"] = fastest_per_circuit["LapTime"].apply(
        lambda s: f"{int(s // 60)}:{s % 60:06.3f}"
    )
    fastest_per_circuit["DriverName"] = fastest_per_circuit[drv_col_laps].apply(get_driver_name)

    has_speed = "SpeedST" in race_laps.columns or "SpeedI1" in race_laps.columns
    if has_speed:
        speed_col = "SpeedST" if "SpeedST" in race_laps.columns else "SpeedI1"
        top_speed_per_circuit = (
            race_laps.dropna(subset=[speed_col])
            .sort_values(speed_col, ascending=False)
            .groupby("EventName").first().reset_index()
        )
        top_speed_per_circuit["DriverName"] = top_speed_per_circuit[drv_col_laps].apply(get_driver_name)

    # Scatter: fastest lap time vs top speed per circuit
    if has_speed:
        scatter_df = fastest_per_circuit[["EventName", "LapTime", "LapTimeStr"]].merge(
            top_speed_per_circuit[["EventName", speed_col, "DriverName"]],
            on="EventName", how="inner",
        )
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=scatter_df[speed_col],
            y=scatter_df["LapTime"],
            mode="markers+text",
            text=scatter_df["EventName"],
            textposition="top center",
            textfont=dict(size=10, color=theme["text_muted"]),
            marker=dict(
                color=scatter_df["LapTime"],
                colorscale=[[0, theme["accent"]], [1, theme["text_muted"]]],
                size=10,
                showscale=False,
            ),
            hovertemplate="<b>%{text}</b><br>Volta mais rápida: %{y:.3f}s<br>Velocidade máx.: %{x} km/h<extra></extra>",
        ))
        layout = plotly_layout(theme, title="Volta Mais Rápida vs Velocidade Máxima por Circuito", height=500)
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="Velocidade Máxima (km/h)")
        fig.update_yaxes(title_text="Volta Mais Rápida de Corrida (s)")
        st.plotly_chart(fig, width="stretch")

    # Table-style breakdown: all circuits ranked by fastest lap + top speed side by side
    st.markdown("<br>", unsafe_allow_html=True)
    col_left, col_right = st.columns(2)

    with col_left:
        lap_ranked = fastest_per_circuit.sort_values("LapTime").head(15)[
            ["EventName", "LapTimeStr", "DriverName"]
        ].reset_index(drop=True)
        lap_ranked.index += 1
        lap_ranked.columns = ["Circuito", "Volta Mais Rápida", "Piloto"]
        st.markdown(f'<p style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:{theme["accent"]};">Voltas Mais Rápidas de Corrida por Circuito</p>', unsafe_allow_html=True)
        st.dataframe(lap_ranked, width="stretch", hide_index=False)

    with col_right:
        if has_speed:
            spd_ranked = top_speed_per_circuit.sort_values(speed_col, ascending=False).head(15)[
                ["EventName", speed_col, "DriverName"]
            ].reset_index(drop=True)
            spd_ranked.index += 1
            spd_ranked.columns = ["Circuito", "Velocidade Máxima (km/h)", "Piloto"]
            st.markdown(f'<p style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:{theme["accent"]};">Armadilhas de Velocidade Máxima por Circuito</p>', unsafe_allow_html=True)
            st.dataframe(spd_ranked, width="stretch", hide_index=False)
        else:
            st.info("Dados de armadilha de velocidade não disponíveis no conjunto coletado.")

# ═══════════════════════════════════════════
# ROW 5 — Points progression across seasons
# ═══════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
section_header("PROGRESSÃO DA TEMPORADA")

if "Points" in df_race.columns:
    # Cumulative points per driver per season
    season_pts = df_race.sort_values(["Year", "RoundNumber"]).assign(
        label=lambda d: d["Year"].astype(str) + " R" + d["RoundNumber"].astype(str)
    )

    year_filter = st.selectbox(
        "Temporada", sorted(df_race["Year"].unique(), reverse=True), key="season_sel"
    )
    season_data = season_pts[season_pts["Year"] == year_filter].copy()

    # Get top 5 drivers of the season
    top5_season = (
        season_data.groupby(driver_col)["Points"].sum().nlargest(5).index.tolist()
    )
    season_top = season_data[season_data[driver_col].isin(top5_season)].copy()

    season_top = season_top.sort_values(["RoundNumber"])
    season_top["CumPoints"] = season_top.groupby(driver_col)["Points"].cumsum()
    season_top["DriverName"] = season_top[driver_col].apply(get_driver_name)

    driver_team_map = (
        season_top.drop_duplicates(subset=[driver_col], keep="last")
        .set_index(driver_col)[team_col]
        .to_dict()
    )
    color_map = {
        get_driver_name(d): get_team_color(t) for d, t in driver_team_map.items()
    }

    fig = line_chart(
        season_top,
        x="RoundNumber",
        y="CumPoints",
        theme=theme,
        title=f"Campeonato {year_filter} — Progressão de Pontos dos Top 5",
        color="DriverName",
        color_map=color_map,
        height=450,
    )
    fig.update_xaxes(title_text="Rodada", dtick=1)
    fig.update_yaxes(title_text="Pontos Acumulados")
    st.plotly_chart(fig, width="stretch")
