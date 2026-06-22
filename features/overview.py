from __future__ import annotations

import pandas as pd
import streamlit as st

from pipelines.risk_pipeline import filter_observations, summarize_by_region
from ui.charts import render_geo_risk_map, render_risk_timeline, render_water_deficit_bar
from ui.components import DashboardFilters, render_risk_card


def render_overview(observations: pd.DataFrame, filters: DashboardFilters) -> None:
    filtered = filter_observations(
        observations,
        filters.regions,
        filters.crops,
        filters.date_range,
        filters.threshold,
    )
    summary = summarize_by_region(filtered)

    if filtered.empty:
        st.warning("Os filtros atuais não retornaram áreas em risco. Reduza o limiar ou amplie o período.")
        return

    max_risk_row = filtered.loc[filtered["risk_score"].idxmax()]
    critical_count = int((filtered["risk_band"] == "Crítico").sum())
    mean_moisture = filtered["soil_moisture"].mean()

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        render_risk_card(
            "Maior risco detectado",
            f"{max_risk_row['risk_score']:.1f}/100",
            str(max_risk_row["region"]),
            str(max_risk_row["risk_band"]),
        )
    with col_b:
        render_risk_card(
            "Eventos críticos",
            str(critical_count),
            "observações acima de 78 pontos",
            "Crítico" if critical_count else "Estável",
        )
    with col_c:
        render_risk_card(
            "Umidade média do solo",
            f"{mean_moisture:.2f}",
            "quanto menor, maior risco de seca",
            "Alerta" if mean_moisture < 0.32 else "Estável",
        )

    map_col, trend_col = st.columns([1.1, 1])
    with map_col:
        st.subheader("Mapa de criticidade")
        render_geo_risk_map(summary)
    with trend_col:
        st.subheader("Tendência por região")
        render_risk_timeline(filtered)

    st.subheader("Déficit hídrico médio")
    render_water_deficit_bar(filtered)

    with st.expander("Dados filtrados"):
        st.dataframe(
            filtered.sort_values("risk_score", ascending=False),
            use_container_width=True,
            hide_index=True,
        )
