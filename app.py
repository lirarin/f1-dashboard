"""
F1 Insights Dashboard (2022–2025)
Run: streamlit run app.py
"""

import streamlit as st

from src.components.charts import render_theme_sidebar

# ── Page Config ──
st.set_page_config(
    page_title="F1 Insights · 2022–2025",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="expanded",
)

with st.sidebar:
    st.markdown("### ⚙️ Configurações")

theme = render_theme_sidebar("theme_radio")

# ── Hero / Welcome ──
accent = theme["accent"]
text_sec = theme["text_secondary"]
bg_card = theme["bg_card"]
border = theme["border"]

st.markdown(
    f"""
<div style="
    background: linear-gradient(135deg, {bg_card} 0%, {theme["bg_secondary"]} 100%);
    border: 1px solid {border};
    border-radius: 20px;
    padding: 3rem 2.5rem;
    margin-bottom: 2rem;
    text-align: center;
">
    <h1 style="
        font-size: 3.5rem;
        font-weight: 900;
        letter-spacing: -0.02em;
        margin: 0;
        line-height: 1.1;
    ">
        F1 <span style="color: {accent};">INSIGHTS</span>
    </h1>
    <p style="
        font-size: 1.4rem;
        font-weight: 300;
        color: {text_sec};
        margin: 0.5rem 0 0 0;
        letter-spacing: 0.15em;
        text-transform: uppercase;
    ">
        2022 — 2025 ERA
    </p>
</div>
""",
    unsafe_allow_html=True,
)

# ── Introduction ──
st.markdown(
    f"""
<div style="
    display: flex; align-items: flex-start; gap: 0.75rem;
    background: {theme["bg_card"]}; border: 1px solid {border};
    border-left: 4px solid {accent}; border-radius: 12px;
    padding: 0.9rem 1.2rem; margin-bottom: 1rem;
">
    <span style="font-size: 1.1rem; flex-shrink: 0; margin-top: 0.05rem;">🎨</span>
    <span style="font-size: 0.88rem; color: {text_sec}; line-height: 1.6;">
        A paleta de cores utilizada nesse dashboard deriva da identidade visual da
        Fórmula 1 e seus respectivos times.
    </span>
</div>
""",
    unsafe_allow_html=True,
)

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown(
        f"""
    <div style="
        background: {bg_card};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 2rem;
    ">
        <h3 style="margin-top: 0;">Sobre este Dashboard</h3>
        <p style="color: {text_sec}; line-height: 1.7; font-size: 1.05rem;">
        Aluno: Breno Mota Ferreira Lima
        Disciplina: Análise e Visualização de Dados
        Turma: DADOS2025.2
        </p>
        <p style="color: {text_sec}; line-height: 1.7; font-size: 1.05rem;">
            Uma exploração interativa da Fórmula 1 ao longo da era de efeito solo
            (2022–2025). A intenção desse dashboard é mostrar o desempenho de cada piloto e
            construtor nas várias corridas que aconteceram durante o regulamento.
        </p>
        <p style="color: {text_sec}; line-height: 1.7; font-size: 1.05rem;">
            Todos os dados são provenientes da biblioteca Python
            <a href="https://docs.fastf1.dev/" target="_blank"
               style="color: {accent}; text-decoration: none; font-weight: 600;">
                FastF1
            </a>
            , que fornece dados detalhados de cronometragem, telemetria e resultados de sessões
            do feed oficial de dados da F1.
        </p>
    </div>
    """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
    <div style="
        background: {bg_card};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 2rem;
    ">
        <h3 style="margin-top: 0;">Navegação Rápida</h3>
        <div style="display: flex; flex-direction: column; gap: 0.8rem; margin-top: 1rem;">
            <div style="
                padding: 0.7rem 1rem;
                background: {theme["bg_secondary"]};
                border-radius: 10px;
                border-left: 3px solid {accent};
            ">
                <span style="font-weight: 700;">🌍 Painel Global</span><br>
                <span style="color: {text_sec}; font-size: 0.85rem;">Destaques da era e estatísticas principais</span>
            </div>
            <div style="
                padding: 0.7rem 1rem;
                background: {theme["bg_secondary"]};
                border-radius: 10px;
                border-left: 3px solid {accent};
            ">
                <span style="font-weight: 700;">🏎️ Desempenho dos Pilotos</span><br>
                <span style="color: {text_sec}; font-size: 0.85rem;">Análises individuais aprofundadas</span>
            </div>
            <div style="
                padding: 0.7rem 1rem;
                background: {theme["bg_secondary"]};
                border-radius: 10px;
                border-left: 3px solid {accent};
            ">
                <span style="font-weight: 700;">🏗️ Construtores</span><br>
                <span style="color: {text_sec}; font-size: 0.85rem;">Classificação e comparações entre equipes</span>
            </div>
            <div style="
                padding: 0.7rem 1rem;
                background: {theme["bg_secondary"]};
                border-radius: 10px;
                border-left: 3px solid {accent};
            ">
                <span style="font-weight: 700;">🏁 Circuitos</span><br>
                <span style="color: {text_sec}; font-size: 0.85rem;">Análise de pistas e recordes</span>
            </div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

# ── Footer ──
st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    f"""
<div style="text-align: center; color: {theme["text_muted"]}; font-size: 0.8rem;">
    Desenvolvido com Streamlit & Plotly · Dados via FastF1 · Temporadas 2022–2025
</div>
""",
    unsafe_allow_html=True,
)
