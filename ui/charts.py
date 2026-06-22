from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR",
    str(Path(__file__).resolve().parents[1] / ".matplotlib-cache"),
)

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import streamlit as st

from ui.components import risk_color


COLOR_MAP = {
    "Crítico": "#dc2626",
    "Alerta": "#f97316",
    "Atenção": "#facc15",
    "Estável": "#16a34a",
}


def render_geo_risk_map(summary: pd.DataFrame) -> None:
    if summary.empty:
        st.info("Nenhuma observação encontrada para os filtros atuais.")
        return

    fig = px.scatter_mapbox(
        summary,
        lat="lat",
        lon="lon",
        size="risk_score",
        color="risk_band",
        color_discrete_map=COLOR_MAP,
        hover_name="region",
        hover_data={
            "risk_score": ":.1f",
            "fire_hotspots": True,
            "rain_mm": ":.1f",
            "soil_moisture": ":.3f",
            "lat": False,
            "lon": False,
        },
        zoom=3,
        height=460,
        size_max=42,
    )
    fig.update_layout(
        mapbox_style="open-street-map",
        margin=dict(l=0, r=0, t=20, b=0),
        legend_title_text="Criticidade",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_risk_timeline(filtered: pd.DataFrame) -> None:
    if filtered.empty:
        st.info("A série temporal aparecerá quando houver dados filtrados.")
        return

    timeline = (
        filtered.groupby(["date", "region"], as_index=False)
        .agg(risk_score=("risk_score", "mean"))
        .sort_values("date")
    )

    fig = px.line(
        timeline,
        x="date",
        y="risk_score",
        color="region",
        markers=True,
        labels={"risk_score": "Risco", "date": "Data", "region": "Região"},
        height=360,
    )
    fig.update_traces(hovertemplate="%{x|%d/%m/%Y}<br>Risco: %{y:.1f}<extra></extra>")
    fig.update_layout(margin=dict(l=0, r=0, t=20, b=0), yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)


def render_water_deficit_bar(filtered: pd.DataFrame) -> None:
    if filtered.empty:
        st.info("Sem dados para calcular déficit hídrico.")
        return

    deficit = (
        filtered.groupby("region", as_index=False)
        .agg(water_deficit_mm=("water_deficit_mm", "mean"), risk_score=("risk_score", "mean"))
        .sort_values("water_deficit_mm", ascending=True)
    )

    colors = [risk_color("Crítico" if score >= 78 else "Alerta" if score >= 58 else "Atenção") for score in deficit["risk_score"]]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.barh(deficit["region"], deficit["water_deficit_mm"], color=colors)
    ax.set_xlabel("Déficit hídrico médio (mm)")
    ax.set_ylabel("")
    ax.grid(axis="x", alpha=0.2)
    ax.spines[["top", "right", "left"]].set_visible(False)
    st.pyplot(fig, clear_figure=True)
