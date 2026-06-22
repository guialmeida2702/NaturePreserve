import streamlit as st

from features.alerts import render_alert_center
from features.overview import render_overview
from providers.mock_satellite_provider import load_environmental_observations
from state.session import initialize_session_state
from ui.components import render_filters, render_header
from ui.theme import apply_theme


st.set_page_config(
    page_title="AgroShield AI",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    apply_theme()
    initialize_session_state()
    render_header()

    with st.spinner("Carregando dados satelitais, climáticos e geolocalizados..."):
        observations = load_environmental_observations()

    filters = render_filters(observations)

    overview_tab, alert_tab, architecture_tab = st.tabs(
        ["Painel operacional", "Decisão humana", "Arquitetura"]
    )

    with overview_tab:
        render_overview(observations, filters)

    with alert_tab:
        render_alert_center(observations, filters)

    with architecture_tab:
        st.subheader("Como a POC atende ao enunciado")
        st.markdown(
            """
            **Camadas implementadas:** `providers/` gera e cacheia os dados brutos,
            `pipelines/` limpa e enriquece as observações, `features/` separa as telas,
            `state/` centraliza `st.session_state`, e `ui/` concentra componentes visuais.

            **Ciclo de execução:** o dataset usa `@st.cache_data`, enquanto decisões
            humanas ficam persistidas em `st.session_state`, evitando perda de estado a
            cada rerun do Streamlit.

            **Objetivo de domínio:** apoiar equipes agrícolas e de defesa civil na
            priorização de talhões/regiões com risco de seca, calor extremo e queimadas.
            """
        )


if __name__ == "__main__":
    main()
