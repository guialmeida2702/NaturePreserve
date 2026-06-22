from __future__ import annotations

from datetime import datetime

import streamlit as st


def initialize_session_state() -> None:
    defaults = {
        "approved_alerts": [],
        "rejected_alerts": [],
        "last_feedback": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def record_human_decision(insight: dict[str, str | float], approved: bool) -> None:
    event = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "region": insight["region"],
        "risk_band": insight["risk_band"],
        "risk_score": insight["risk_score"],
        "action": insight["action"],
    }

    if approved:
        st.session_state.approved_alerts.append(event)
        st.session_state.last_feedback = "Alerta aprovado e registrado para envio."
    else:
        st.session_state.rejected_alerts.append(event)
        st.session_state.last_feedback = "Alerta rejeitado. O sistema manteve o caso em observação."
