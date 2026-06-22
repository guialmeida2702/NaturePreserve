from __future__ import annotations

import pandas as pd
import streamlit as st

from pipelines.risk_pipeline import filter_observations, generate_priority_insight
from state.session import record_human_decision
from ui.components import DashboardFilters, render_risk_card


def render_alert_center(observations: pd.DataFrame, filters: DashboardFilters) -> None:
    filtered = filter_observations(
        observations,
        filters.regions,
        filters.crops,
        filters.date_range,
        filters.threshold,
    )
    insight = generate_priority_insight(filtered)

    st.subheader("Insight sugerido pelo sistema")
    st.markdown(
        f"""
        <div class="insight-box">
            <strong>{insight['message']}</strong><br>
            Ação recomendada: {insight['action']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_col, decision_col = st.columns([0.85, 1.15])
    with metric_col:
        render_risk_card(
            "Prioridade atual",
            f"{insight['risk_score']:.1f}/100",
            str(insight["region"]),
            str(insight["risk_band"]),
        )

    with decision_col:
        st.write("Confirmação humana obrigatória")
        approve_col, reject_col = st.columns(2)
        with approve_col:
            if st.button("Aprovar alerta", type="primary", use_container_width=True):
                record_human_decision(insight, approved=True)
        with reject_col:
            if st.button("Rejeitar alerta", use_container_width=True):
                record_human_decision(insight, approved=False)

        if st.session_state.last_feedback:
            st.success(st.session_state.last_feedback)

    st.divider()
    approved_col, rejected_col = st.columns(2)
    with approved_col:
        st.caption("Alertas aprovados")
        st.dataframe(st.session_state.approved_alerts, use_container_width=True, hide_index=True)
    with rejected_col:
        st.caption("Alertas rejeitados")
        st.dataframe(st.session_state.rejected_alerts, use_container_width=True, hide_index=True)
