from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        [data-testid="stMetricValue"] {
            font-size: 1.45rem;
        }
        .risk-card {
            border: 1px solid #e6e8eb;
            border-left-width: 8px;
            border-radius: 8px;
            padding: 0.85rem 1rem;
            background: #ffffff;
            min-height: 112px;
        }
        .risk-card strong {
            display: block;
            color: #1f2937;
            font-size: 0.86rem;
            margin-bottom: 0.45rem;
        }
        .risk-card span {
            color: #374151;
            font-size: 1.35rem;
            font-weight: 700;
        }
        .risk-card small {
            display: block;
            color: #6b7280;
            margin-top: 0.35rem;
        }
        .band-Crítico { border-left-color: #dc2626; }
        .band-Alerta { border-left-color: #f97316; }
        .band-Atenção { border-left-color: #facc15; }
        .band-Estável { border-left-color: #16a34a; }
        .insight-box {
            border: 1px solid #d1d5db;
            border-radius: 8px;
            padding: 1rem;
            background: #f9fafb;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
