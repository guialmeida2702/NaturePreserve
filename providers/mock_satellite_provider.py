from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import streamlit as st


REGIONS = {
    "Norte do Paraná": {"lat": -23.31, "lon": -51.16, "crop": "Soja"},
    "Triângulo Mineiro": {"lat": -18.92, "lon": -48.28, "crop": "Milho"},
    "Oeste da Bahia": {"lat": -12.15, "lon": -45.00, "crop": "Algodão"},
    "Sul do Mato Grosso": {"lat": -16.46, "lon": -54.64, "crop": "Soja"},
    "Vale do São Francisco": {"lat": -9.39, "lon": -40.50, "crop": "Uva"},
}


@st.cache_data(show_spinner=False, ttl=3600)
def load_environmental_observations(days: int = 90, seed: int = 42) -> pd.DataFrame:
    """Simulates costly satellite/weather ingestion and caches the result."""
    rng = np.random.default_rng(seed)
    end_date = date.today()
    rows: list[dict[str, object]] = []

    for day_offset in range(days):
        current_date = end_date - timedelta(days=days - day_offset - 1)
        seasonal_pressure = np.sin(day_offset / 11) * 0.13

        for region, metadata in REGIONS.items():
            dryness = np.clip(rng.normal(0.52 + seasonal_pressure, 0.16), 0.05, 0.98)
            rain_mm = np.clip(rng.gamma(2.2, 5.5) * (1.05 - dryness), 0, 70)
            temperature_c = np.clip(rng.normal(29 + dryness * 8, 3.2), 18, 45)
            wind_kmh = np.clip(rng.normal(17 + dryness * 11, 6), 2, 58)
            ndvi = np.clip(rng.normal(0.78 - dryness * 0.45, 0.07), 0.12, 0.92)
            soil_moisture = np.clip(rng.normal(0.62 - dryness * 0.42, 0.08), 0.06, 0.88)
            smoke_index = np.clip(rng.normal(dryness * 55, 18), 0, 100)
            fire_hotspots = int(rng.poisson(max(0.1, dryness * 4.5 - rain_mm / 18)))

            rows.append(
                {
                    "date": pd.Timestamp(current_date),
                    "region": region,
                    "crop": metadata["crop"],
                    "lat": metadata["lat"] + rng.normal(0, 0.09),
                    "lon": metadata["lon"] + rng.normal(0, 0.09),
                    "rain_mm": round(float(rain_mm), 1),
                    "temperature_c": round(float(temperature_c), 1),
                    "wind_kmh": round(float(wind_kmh), 1),
                    "ndvi": round(float(ndvi), 3),
                    "soil_moisture": round(float(soil_moisture), 3),
                    "smoke_index": round(float(smoke_index), 1),
                    "fire_hotspots": fire_hotspots,
                }
            )

    return pd.DataFrame(rows)
