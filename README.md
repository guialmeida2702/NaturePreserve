# AgroShield AI

Dashboard interativo em Streamlit para apoiar decisões agrícolas e ambientais em cenários de seca, calor extremo e risco de queimadas. A POC transforma dados satelitais, climáticos e geolocalizados simulados em indicadores de criticidade, mapas, tendências e um fluxo de confirmação humana para envio de alertas.

## Problema resolvido

Produtores, cooperativas e equipes de defesa civil precisam decidir rapidamente quais regiões devem receber irrigação emergencial, monitoramento reforçado ou alerta preventivo. O AgroShield AI prioriza áreas de risco combinando NDVI, umidade do solo, chuva, temperatura, vento, fumaça e focos térmicos.

## Fonte de dados

Para a POC, os dados são mockados em `providers/mock_satellite_provider.py`, simulando séries temporais de 90 dias para regiões agrícolas brasileiras. A estrutura representa dados que poderiam vir de APIs como INMET, NASA FIRMS, Sentinel/NDVI ou bases geoespaciais estaduais.

## Framework escolhido

O projeto usa **Streamlit** pela velocidade de prototipação, suporte nativo a sidebar/tabs/colunas, boa integração com Plotly e facilidade para demonstrar `st.session_state` e `@st.cache_data`, dois requisitos centrais do enunciado.

## Arquitetura

```mermaid
flowchart LR
    A["providers/ mock de dados brutos"] --> B["pipelines/ limpeza, filtros e score de risco"]
    B --> C["features/ telas do dashboard"]
    D["state/ session_state"] --> C
    E["ui/ componentes e gráficos"] --> C
    C --> F["app.py Streamlit"]
```

## Estrutura de pastas

```text
.
├── app.py
├── requirements.txt
├── README.md
├── providers/
├── pipelines/
├── features/
├── state/
└── ui/
```

## Requisitos atendidos

- `st.session_state` para persistir alertas aprovados/rejeitados e feedback do usuário.
- `@st.cache_data` no provider e no pipeline para evitar recomputações custosas a cada rerun.
- Arquitetura componentizada em `providers/`, `pipelines/`, `features/`, `state/` e `ui/`.
- Quatro filtros interativos: regiões, culturas, intervalo de datas e limiar mínimo de risco.
- Três visualizações: mapa Plotly, linha temporal Plotly e gráfico Matplotlib de déficit hídrico.
- Componente reutilizável `render_risk_card`, usado no painel e no centro de decisão.
- Layout com sidebar, tabs, colunas, expander e tabela operacional.
- Design para latência com spinner de carregamento.
- Cores semânticas para risco: verde, amarelo, laranja e vermelho.
- Human-in-the-loop: usuário aprova ou rejeita o alerta sugerido pelo sistema.

## Como executar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Roteiro sugerido para o vídeo

1. Apresentar o problema: decisão rápida em risco climático agrícola e queimadas.
2. Demonstrar os filtros, o mapa, a linha temporal e o gráfico de déficit hídrico.
3. Mostrar o spinner e explicar o cache.
4. Aprovar ou rejeitar um insight no centro de decisão humana.
5. Abrir rapidamente as pastas `providers/`, `pipelines/`, `features/`, `state/` e `ui/` para evidenciar a autoria e a arquitetura.
