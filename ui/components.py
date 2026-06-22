from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
import streamlit as st


@dataclass(frozen=True)
class DashboardFilters:
    regions: list[str]
    crops: list[str]
    date_range: tuple[pd.Timestamp, pd.Timestamp]
    threshold: int


def render_header() -> None:
    st.title("AgroShield AI")
    st.caption(
        "Dashboard geoespacial para priorizar risco climático, seca e queimadas em áreas agrícolas."
    )


def render_filters(observations: pd.DataFrame) -> DashboardFilters:
    min_date = observations["date"].min().date()
    max_date = observations["date"].max().date()
    regions = sorted(observations["region"].unique())
    crops = sorted(observations["crop"].unique())

    with st.sidebar:
        st.header("Filtros operacionais")
        selected_regions = st.multiselect("Regiões", regions, default=regions)
        selected_crops = st.multiselect("Culturas", crops, default=crops)
        selected_dates = st.date_input(
            "Intervalo de datas",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )
        threshold = st.slider("Limiar mínimo de risco", 0, 100, 35, step=5)

        if len(selected_dates) != 2:
            selected_dates = (min_date, max_date)

        st.divider()
        st.caption("O cache evita regenerar dados mockados a cada rerun.")

    return DashboardFilters(
        regions=selected_regions or regions,
        crops=selected_crops or crops,
        date_range=(
            pd.Timestamp(selected_dates[0]),
            pd.Timestamp(selected_dates[1]),
        ),
        threshold=threshold,
    )


def risk_color(band: str) -> str:
    return {
        "Crítico": "#dc2626",
        "Alerta": "#f97316",
        "Atenção": "#facc15",
        "Estável": "#16a34a",
    }.get(band, "#6b7280")


def render_risk_card(title: str, value: str, detail: str, band: str) -> None:
    st.markdown(
        f"""
        <div class="risk-card band-{band}">
            <strong>{title}</strong>
            <span>{value}</span>
            <small>{detail}</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
