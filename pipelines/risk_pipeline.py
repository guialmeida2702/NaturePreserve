from __future__ import annotations

import pandas as pd
import streamlit as st


def _risk_band(score: float) -> str:
    if score >= 78:
        return "Crítico"
    if score >= 58:
        return "Alerta"
    if score >= 38:
        return "Atenção"
    return "Estável"


@st.cache_data(show_spinner=False)
def enrich_risk_indicators(observations: pd.DataFrame) -> pd.DataFrame:
    data = observations.copy()

    drought_component = (1 - data["soil_moisture"]) * 34
    vegetation_component = (1 - data["ndvi"]) * 28
    heat_component = ((data["temperature_c"] - 24).clip(lower=0) / 20) * 18
    smoke_component = (data["smoke_index"] / 100) * 12
    hotspot_component = data["fire_hotspots"].clip(upper=8) * 3
    wind_component = (data["wind_kmh"].clip(upper=60) / 60) * 8

    data["risk_score"] = (
        drought_component
        + vegetation_component
        + heat_component
        + smoke_component
        + hotspot_component
        + wind_component
    ).clip(0, 100).round(1)
    data["risk_band"] = data["risk_score"].apply(_risk_band)
    data["water_deficit_mm"] = (42 - data["rain_mm"]).clip(lower=0).round(1)
    data["recommended_action"] = data["risk_band"].map(
        {
            "Crítico": "Enviar alerta e mobilizar irrigação/brigada preventiva",
            "Alerta": "Acionar monitoramento reforçado nas próximas 24h",
            "Atenção": "Revisar janela de irrigação e acompanhar tendência",
            "Estável": "Manter rotina operacional",
        }
    )

    return data


def filter_observations(
    observations: pd.DataFrame,
    regions: list[str],
    crops: list[str],
    date_range: tuple[pd.Timestamp, pd.Timestamp],
    threshold: int,
) -> pd.DataFrame:
    start_date, end_date = date_range
    enriched = enrich_risk_indicators(observations)

    return enriched[
        (enriched["region"].isin(regions))
        & (enriched["crop"].isin(crops))
        & (enriched["date"].dt.date >= start_date.date())
        & (enriched["date"].dt.date <= end_date.date())
        & (enriched["risk_score"] >= threshold)
    ].copy()


def summarize_by_region(filtered: pd.DataFrame) -> pd.DataFrame:
    if filtered.empty:
        return pd.DataFrame(
            columns=[
                "region",
                "risk_score",
                "fire_hotspots",
                "rain_mm",
                "soil_moisture",
                "lat",
                "lon",
                "risk_band",
            ]
        )

    summary = (
        filtered.groupby("region", as_index=False)
        .agg(
            risk_score=("risk_score", "mean"),
            fire_hotspots=("fire_hotspots", "sum"),
            rain_mm=("rain_mm", "sum"),
            soil_moisture=("soil_moisture", "mean"),
            lat=("lat", "mean"),
            lon=("lon", "mean"),
        )
        .round({"risk_score": 1, "rain_mm": 1, "soil_moisture": 3})
    )
    summary["risk_band"] = summary["risk_score"].apply(_risk_band)
    return summary.sort_values("risk_score", ascending=False)


def generate_priority_insight(filtered: pd.DataFrame) -> dict[str, str | float]:
    if filtered.empty:
        return {
            "region": "Nenhuma região",
            "risk_score": 0.0,
            "risk_band": "Estável",
            "message": "Nenhum alerta supera os filtros atuais.",
            "action": "Aguardar novos dados",
        }

    latest = filtered.sort_values(["risk_score", "date"], ascending=[False, False]).iloc[0]
    message = (
        f"{latest['region']} atingiu risco {latest['risk_band'].lower()} "
        f"({latest['risk_score']:.1f}/100), com NDVI {latest['ndvi']:.2f}, "
        f"umidade do solo {latest['soil_moisture']:.2f} e "
        f"{int(latest['fire_hotspots'])} focos térmicos."
    )

    return {
        "region": str(latest["region"]),
        "risk_score": float(latest["risk_score"]),
        "risk_band": str(latest["risk_band"]),
        "message": message,
        "action": str(latest["recommended_action"]),
    }
