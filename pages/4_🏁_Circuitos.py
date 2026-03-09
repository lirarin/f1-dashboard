"""Page 5 — Circuits: Track records, driver rankings, flags, and race-day conditions."""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.config.circuits import get_circuit_data
from src.config.teams import DNF_STATUSES, get_driver_name, get_team_color
from src.config.theme import plotly_layout
from src.components.charts import (
    build_team_color_map,
    card,
    horizontal_bar,
    line_chart,
    render_theme_sidebar,
    section_header,
)
from src.components.circuit_map import draw_circuit_map
from src.data.loader import (
    load_laps,
    load_results,
    load_weather,
    race_results,
    resolve_driver_col,
    resolve_team_col,
)

st.set_page_config(page_title="Circuitos · F1 Insights", page_icon="🏁", layout="wide")

theme = render_theme_sidebar("theme_circuits")

# ── Data ──
df_results = load_results()
df_laps = load_laps()
df_race = race_results(df_results)

driver_col = resolve_driver_col(df_race)
team_col = resolve_team_col(df_race)
drv_col_laps = resolve_driver_col(df_laps)

st.markdown("# 🏁 Circuitos")

# ── Circuit selector ──
circuits = sorted(df_laps["EventName"].dropna().unique())

with st.sidebar:
    st.markdown("---")
    st.markdown("### Escolha o Circuito")
    selected_circuit = st.selectbox("Grande Prêmio", circuits, key="circuit_sel")

st.markdown(
    f'<p style="color:{theme["text_secondary"]}; font-size:1.1rem;">{selected_circuit}</p>',
    unsafe_allow_html=True,
)
st.markdown("---")

# ── Circuit layout card ──
circuit_meta = get_circuit_data(selected_circuit)
import unicodedata as _ud
_slug = _ud.normalize("NFKD", selected_circuit.lower()).encode("ascii", "ignore").decode().replace(" ", "_").replace("'", "")
_img_ext = (
    "png" if Path(f"static/circuits/{_slug}.png").exists()
    else "jpg" if Path(f"static/circuits/{_slug}.jpg").exists()
    else None
)
_img_url = f"app/static/circuits/{_slug}.{_img_ext}" if _img_ext else ""
_img_exists = _img_ext is not None

_location = circuit_meta["location"] if circuit_meta else ""

# ── Top: full-width circuit photo ──
_img_inner = (
    f'<img src="{_img_url}" style="width:100%;height:100%;object-fit:cover;">'
    if _img_exists else
    f'<span style="color:{theme["text_muted"]};font-size:0.85rem;">Sem foto do circuito — '
    f'adicione uma imagem em <code>static/circuits/{_slug}.png</code></span>'
)
st.markdown(
    f'<div style="width:100%;aspect-ratio:16/9;border-radius:16px 16px 0 0;overflow:hidden;'
    f'background:{theme["bg_secondary"]};border:1px solid {theme["border"]};'
    f'border-bottom:none;display:flex;align-items:center;justify-content:center;">'
    + _img_inner
    + f'</div>',
    unsafe_allow_html=True,
)

# ── Bottom: track map (left) + circuit info (right) ──
col_map, col_info = st.columns([3, 2], gap="small")

with col_map:
    _map_year = int(
        df_race[df_race["EventName"] == selected_circuit]["Year"].max()
    ) if not df_race[df_race["EventName"] == selected_circuit].empty else 2024
    with st.spinner("Carregando mapa do circuito…"):
        _fig_map = draw_circuit_map(selected_circuit, _map_year, theme, height=340)
    if _fig_map:
        st.plotly_chart(_fig_map, width="stretch")
    else:
        st.markdown(
            f'<div style="height:340px;display:flex;align-items:center;justify-content:center;'
            f'background:{theme["bg_card"]};border:1px solid {theme["border"]};border-radius:0 0 0 16px;">'
            f'<span style="color:{theme["text_muted"]};font-size:0.85rem;">'
            f'Mapa do circuito indisponível (dados FastF1 não carregados)</span></div>',
            unsafe_allow_html=True,
        )

with col_info:
    def _pill(icon, label, val):
        return (
            f'<div style="display:flex;flex-direction:column;align-items:center;'
            f'background:{theme["bg_secondary"]};border:1px solid {theme["border"]};'
            f'border-radius:10px;padding:0.6rem 1rem;min-width:80px;flex:1;">'
            f'<span style="font-size:1.1rem;">{icon}</span>'
            f'<span style="font-size:1rem;font-weight:700;color:{theme["text_primary"]};">{val}</span>'
            f'<span style="font-size:0.62rem;text-transform:uppercase;letter-spacing:0.08em;'
            f'color:{theme["text_muted"]};">{label}</span>'
            f'</div>'
        )

    _info_pills = ""
    if circuit_meta:
        _info_pills = (
            f'<div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-top:1rem;">'
            + _pill("📏", "Comprimento", f'{circuit_meta["length_km"]:.3f} km')
            + _pill("🔄", "Curvas", circuit_meta["turns"])
            + f'</div>'
            + f'<div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-top:0.5rem;">'
            + _pill("🏁", "Voltas", circuit_meta["laps"])
            + _pill("📡", "Zonas DRS", circuit_meta["drs_zones"])
            + f'</div>'
        )

    st.markdown(
        f'<div style="height:340px;background:{theme["bg_card"]};border:1px solid {theme["border"]};'
        f'border-radius:0 0 16px 0;padding:1.25rem 1.5rem;display:flex;flex-direction:column;justify-content:center;">'
        f'<div style="font-size:1.3rem;font-weight:900;color:{theme["text_primary"]};line-height:1.2;">'
        f'{selected_circuit}</div>'
        f'<div style="font-size:0.85rem;color:{theme["text_secondary"]};margin-top:0.3rem;">'
        f'📍 {_location}</div>'
        + _info_pills
        + f'</div>',
        unsafe_allow_html=True,
    )

st.markdown("<br>", unsafe_allow_html=True)

# Filter data for this circuit
circuit_laps = df_laps[df_laps["EventName"] == selected_circuit].copy()
circuit_race_laps = circuit_laps[circuit_laps["SessionType"] == "R"].copy()
circuit_results = df_race[df_race["EventName"] == selected_circuit].copy()

# ═══════════════════════════════════════════
# ROW 1 — Circuit overview cards
# ═══════════════════════════════════════════
section_header("VISÃO GERAL DO CIRCUITO")

years_raced = sorted(circuit_results["Year"].unique())
total_editions = len(years_raced)

# Fastest ever lap
valid_laps = circuit_race_laps.dropna(subset=["LapTime"])
valid_laps = valid_laps[valid_laps["LapTime"] > 0]

if not valid_laps.empty:
    fastest_idx = valid_laps["LapTime"].idxmin()
    fastest_row = valid_laps.loc[fastest_idx]
    fastest_time = fastest_row["LapTime"]
    fastest_driver = fastest_row.get(drv_col_laps, fastest_row.get(driver_col, "N/A"))
    fastest_year = fastest_row["Year"]
    fastest_str = f"{int(fastest_time // 60)}:{fastest_time % 60:06.3f}"
else:
    fastest_str = "N/A"
    fastest_driver = "N/A"
    fastest_year = "N/A"

# Most wins at this circuit
if "Position" in circuit_results.columns:
    circuit_wins = circuit_results[circuit_results["Position"] == 1.0][
        driver_col
    ].value_counts()
    top_circuit_winner = circuit_wins.index[0] if len(circuit_wins) > 0 else "N/A"
    top_circuit_wins = circuit_wins.iloc[0] if len(circuit_wins) > 0 else 0
else:
    top_circuit_winner = "N/A"
    top_circuit_wins = 0

# Total laps raced
total_laps = len(circuit_race_laps)

c1, c2, c3, c4 = st.columns(4)
with c1:
    card(
        "Volta Mais Rápida",
        fastest_str,
        f"{get_driver_name(str(fastest_driver))} ({fastest_year})",
        accent=True,
    )
with c2:
    card("Mais Vitórias Aqui", top_circuit_wins, get_driver_name(top_circuit_winner))
with c3:
    card("Edições", total_editions, f"{', '.join(str(y) for y in years_raced)}")
with c4:
    card("Total de Voltas", f"{total_laps:,}", "em todos os anos")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 2 — Fastest laps ranking across all years
# ═══════════════════════════════════════════
section_header("RECORDES DE VOLTA MAIS RÁPIDA")

if not valid_laps.empty:
    # Get fastest lap per driver across all years
    fastest_per_driver = (
        valid_laps.sort_values("LapTime")
        .groupby(drv_col_laps)
        .first()
        .reset_index()
        .sort_values("LapTime")
        .head(15)
    )
    fastest_per_driver["DriverName"] = fastest_per_driver[drv_col_laps].apply(
        get_driver_name
    )
    fastest_per_driver["TimeStr"] = fastest_per_driver["LapTime"].apply(
        lambda s: f"{int(s // 60)}:{s % 60:06.3f}"
    )
    fastest_per_driver["Label"] = (
        fastest_per_driver["DriverName"]
        + " ("
        + fastest_per_driver["Year"].astype(str)
        + ")"
    )

    col_left, col_right = st.columns(2)

    with col_left:
        t_col = "Team" if "Team" in fastest_per_driver.columns else team_col
        st.markdown(
            f'<p style="font-size:0.75rem;font-weight:700;text-transform:uppercase;'
            f'letter-spacing:0.1em;color:{theme["accent"]};margin-bottom:0.6rem;">'
            f"Voltas Mais Rápidas de Todos os Tempos Neste Circuito</p>",
            unsafe_allow_html=True,
        )
        rows_html = ""
        for rank, (_, row) in enumerate(fastest_per_driver.iterrows(), start=1):
            tc = get_team_color(row.get(t_col, ""))
            is_first = rank == 1
            bg = f"{tc}18" if is_first else "transparent"
            border = f"2px solid {tc}55" if is_first else f"1px solid {theme['border']}"
            rows_html += (
                f'<div style="display:flex;align-items:center;gap:0.8rem;'
                f"padding:0.5rem 0.8rem;border-radius:10px;margin-bottom:0.35rem;"
                f'background:{bg};border:{border};">'
                f'<span style="font-size:0.75rem;font-weight:700;color:{theme["text_muted"]};'
                f'min-width:1.4rem;text-align:right;">{rank}</span>'
                f'<div style="width:3px;height:20px;background:{tc};border-radius:2px;flex-shrink:0;"></div>'
                f'<div style="flex:1;">'
                f'<div style="font-weight:700;font-size:0.9rem;color:{theme["text_primary"]};">'
                f"{row['DriverName']}</div>"
                f'<div style="font-size:0.75rem;color:{theme["text_muted"]};">'
                f"{row.get(t_col, '')} · {int(row['Year'])}</div>"
                f"</div>"
                f'<span style="font-weight:700;font-size:0.95rem;color:{"" if rank > 1 else theme["accent"]}'
                f';color:{tc if is_first else theme["text_secondary"]};">{row["TimeStr"]}</span>'
                f"</div>"
            )
        st.markdown(
            f'<div style="height:500px;overflow-y:auto;">{rows_html}</div>',
            unsafe_allow_html=True,
        )

    with col_right:
        # Fastest lap per year progression
        fastest_per_year = (
            valid_laps.sort_values("LapTime")
            .groupby("Year")
            .first()
            .reset_index()
            .sort_values("Year")
        )
        fastest_per_year["DriverName"] = fastest_per_year[drv_col_laps].apply(
            get_driver_name
        )

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=fastest_per_year["Year"],
                y=fastest_per_year["LapTime"],
                mode="lines+markers+text",
                text=fastest_per_year["DriverName"],
                textposition="top center",
                textfont=dict(size=11, color=theme["text_secondary"]),
                marker=dict(color=theme["accent"], size=10),
                line=dict(color=theme["accent"], width=2),
            )
        )
        layout = plotly_layout(
            theme, title="Progressão do Recorde da Pista por Ano", height=500
        )
        fig.update_layout(**layout)
        fig.update_xaxes(title_text="Ano", dtick=1)
        fig.update_yaxes(title_text="Tempo de Volta (segundos)")
        st.plotly_chart(fig, width="stretch")
else:
    st.info("Nenhum dado de tempo de volta válido disponível para este circuito.")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 3 — Best Drivers at This Circuit
# ═══════════════════════════════════════════
section_header("MELHORES DESEMPENHOS")

if "Position" in circuit_results.columns and "Points" in circuit_results.columns:
    driver_circuit = (
        circuit_results.groupby(driver_col)
        .agg(
            AvgPos=("Position", "mean"),
            TotalPts=("Points", "sum"),
            BestFinish=("Position", "min"),
            Races=("Position", "count"),
        )
        .reset_index()
    )

    # Require at least 2 appearances
    driver_circuit = driver_circuit[driver_circuit["Races"] >= 2].copy()
    driver_circuit["DriverName"] = driver_circuit[driver_col].apply(get_driver_name)

    col_left, col_right = st.columns(2)

    with col_left:
        by_pts = driver_circuit.sort_values("TotalPts", ascending=False).head(10)
        driver_teams = circuit_results.drop_duplicates(
            subset=[driver_col], keep="last"
        )[[driver_col, team_col]]
        by_pts = by_pts.merge(driver_teams, on=driver_col, how="left")

        fig = horizontal_bar(
            by_pts,
            names="DriverName",
            values="TotalPts",
            theme=theme,
            title="Maiores Pontuadores Neste Circuito",
            color_col=team_col,
            height=420,
        )
        st.plotly_chart(fig, width="stretch")

    with col_right:
        by_pos = driver_circuit.sort_values("AvgPos").head(10)
        by_pos = by_pos.merge(driver_teams, on=driver_col, how="left")

        fig = horizontal_bar(
            by_pos,
            names="DriverName",
            values="AvgPos",
            theme=theme,
            title="Melhor Posição Média de Chegada (mín. 2 corridas)",
            color_col=team_col,
            height=420,
        )
        fig.update_xaxes(title_text="Posição Média")
        st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 4 — Race incidents / Status breakdown
# ═══════════════════════════════════════════
section_header("STATUS & INCIDENTES DA CORRIDA")

status_counts = circuit_results["Status"].value_counts().reset_index()
status_counts.columns = ["Status", "Count"]


# Categorize statuses
def categorize_status(status):
    s = str(status).lower()
    if status in DNF_STATUSES:
        return "Finished"
    elif "collision" in s or "accident" in s or "crash" in s or "contact" in s:
        return "Collision"
    elif (
        "engine" in s
        or "power" in s
        or "gearbox" in s
        or "hydraulic" in s
        or "electrical" in s
    ):
        return "Mechanical"
    elif "spun" in s or "off track" in s:
        return "Driver Error"
    elif "disqualified" in s:
        return "Disqualified"
    else:
        return "Other DNF"


status_counts["Category"] = status_counts["Status"].apply(categorize_status)
category_counts = (
    status_counts.groupby("Category")["Count"]
    .sum()
    .reset_index()
    .sort_values("Count", ascending=False)
)

category_labels_pt = {
    "Finished": "Terminou",
    "Collision": "Colisão",
    "Mechanical": "Mecânico",
    "Driver Error": "Erro do Piloto",
    "Disqualified": "Desclassificado",
    "Other DNF": "Outro DNF",
}

col_left, col_right = st.columns(2)

with col_left:
    category_colors = {
        "Finished": theme["success"],
        "Collision": theme["danger"],
        "Mechanical": theme["warning"],
        "Driver Error": "#FF6B35",
        "Disqualified": "#9B59B6",
        "Other DNF": theme["text_muted"],
    }
    fig = go.Figure(
        go.Pie(
            labels=category_counts["Category"].map(lambda c: category_labels_pt.get(c, c)),
            values=category_counts["Count"],
            hole=0.5,
            marker=dict(
                colors=[
                    category_colors.get(c, theme["accent"])
                    for c in category_counts["Category"]
                ]
            ),
            textfont=dict(color=theme["text_primary"]),
        )
    )
    layout = plotly_layout(theme, title="Resultado das Corridas", height=400)
    fig.update_layout(**layout)
    st.plotly_chart(fig, width="stretch")

with col_right:
    # DNFs per year at this circuit
    dnf_mask = ~circuit_results["Status"].isin(DNF_STATUSES)
    dnfs_per_year = (
        circuit_results[dnf_mask].groupby("Year").size().reset_index(name="DNFs")
    )
    all_years = pd.DataFrame({"Year": years_raced})
    dnfs_per_year = all_years.merge(dnfs_per_year, on="Year", how="left").fillna(0)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=dnfs_per_year["Year"],
            y=dnfs_per_year["DNFs"],
            marker_color=theme["danger"],
            text=dnfs_per_year["DNFs"].astype(int),
            textposition="outside",
            textfont=dict(color=theme["text_secondary"]),
        )
    )
    layout = plotly_layout(theme, title="DNFs por Ano Neste Circuito", height=400)
    fig.update_layout(**layout)
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(title_text="Número de DNFs")
    st.plotly_chart(fig, width="stretch")

st.markdown("<br>", unsafe_allow_html=True)

# ═══════════════════════════════════════════
# ROW 5 — Weather
# ═══════════════════════════════════════════
section_header("CONDIÇÕES DO DIA DE CORRIDA")

df_weather = load_weather()

if df_weather is None:
    st.markdown(
        f'<div class="bento-card">'
        f'<div class="card-label">Dados Climáticos Não Disponíveis</div>'
        f'<p style="color:{theme["text_secondary"]};margin-top:0.5rem;">'
        f'Execute <code>python prepare_data.py --weather</code> para coletar as condições do início da corrida.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
else:
    circuit_weather = df_weather[df_weather["EventName"] == selected_circuit].sort_values("Year")

    if circuit_weather.empty:
        st.info("Nenhum dado climático coletado para este circuito ainda.")
    else:
        def wind_arrow(degrees):
            dirs = ["N","NE","E","SE","S","SW","W","NW"]
            return dirs[int((degrees + 22.5) % 360 // 45)]

        rows_html = ""
        for _, w in circuit_weather.iterrows():
            rain = bool(w["Rainfall"])
            rain_badge = (
                f'<span style="background:{theme["accent"]}22;color:{theme["accent"]};'
                f'border:1px solid {theme["accent"]}55;border-radius:6px;'
                f'font-size:0.7rem;font-weight:700;padding:0.15rem 0.5rem;">🌧 Chuva</span>'
                if rain else
                f'<span style="background:{theme["success"]}22;color:{theme["success"]};'
                f'border:1px solid {theme["success"]}55;border-radius:6px;'
                f'font-size:0.7rem;font-weight:700;padding:0.15rem 0.5rem;">☀ Seco</span>'
            )

            def stat(icon, label, val):
                return (
                    f'<div style="display:flex;flex-direction:column;align-items:center;'
                    f'min-width:64px;">'
                    f'<span style="font-size:1rem;">{icon}</span>'
                    f'<span style="font-size:0.95rem;font-weight:700;color:{theme["text_primary"]};">{val}</span>'
                    f'<span style="font-size:0.65rem;color:{theme["text_muted"]};text-transform:uppercase;'
                    f'letter-spacing:0.06em;">{label}</span>'
                    f'</div>'
                )

            rows_html += (
                f'<div style="display:flex;align-items:center;gap:1.2rem;'
                f'padding:0.75rem 1rem;border-radius:12px;margin-bottom:0.5rem;'
                f'background:{theme["bg_card"]};border:1px solid {theme["border"]};">'
                f'<div style="font-size:1.6rem;font-weight:900;color:{theme["text_muted"]};'
                f'min-width:3rem;text-align:center;">{int(w["Year"])}</div>'
                f'<div style="width:1px;align-self:stretch;background:{theme["border"]};margin:0.1rem 0;"></div>'
                + stat("🌡️", "Ar", f'{w["AirTemp"]:.0f}°C')
                + stat("🛣️", "Pista", f'{w["TrackTemp"]:.0f}°C')
                + stat("💧", "Umidade", f'{w["Humidity"]:.0f}%')
                + stat("💨", "Vento", f'{w["WindSpeed"]:.0f} km/h {wind_arrow(w["WindDirection"])}')
                + f'<div style="margin-left:auto;">{rain_badge}</div>'
                f'</div>'
            )

        st.markdown(rows_html, unsafe_allow_html=True)
