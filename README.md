# Orbital Climate Simulator

Dashboard interativo e CLI em Python para simulação conceitual de uma frota de drones de Gerenciamento de Radiação Solar (SRM).

![CI](https://github.com/yanpefnsc/orbital-climate-simulator/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)

<p align="center">
  <img src="dashboard-preview.png" alt="Dashboard Streamlit com malha 2D da frota, curva de irradiância, telemetria e indicadores da missão" width="900">
</p>

## Problema

Explorar, de forma visual, a relação entre consumo de combustível, densidade de cobertura e atenuação da irradiância ao variar o tamanho da frota e o tempo de missão.

> **Aviso:** simulador educacional e conceitual. Usa fórmulas heurísticas simplificadas; não é um modelo de física atmosférica.

## Funcionalidades

- **Dashboard Streamlit:** parâmetros de missão, malha 2D da frota, curva de irradiância em 24 h, telemetria por drone e indicadores.
- **Simulação:** de 5 a 100 drones em grade, com perfis regionais, consumo de combustível, dispersão de partículas e status (`NOMINAL`, `LOW_FUEL`, `DEPLETED`).
- **Persistência em SQLite:** missões e telemetria salvas com chave estrangeira.
- **Exportação:** telemetria em CSV pelo dashboard.
- **CLI:** execução de um cenário completo com `main.py`.

## Tecnologias

Python · Streamlit · SQLite · pandas · NumPy · Matplotlib · pytest · GitHub Actions

## Como executar

```bash
git clone https://github.com/yanpefnsc/orbital-climate-simulator.git
cd orbital-climate-simulator
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py             # dashboard
python main.py                   # cenário via CLI
```

## Testes

```bash
python -m pytest -v
```

Cobrem o comportamento do drone, a validação do simulador, a simulação sem mutar a frota, a persistência em SQLite e a geração dos gráficos. Executados automaticamente no GitHub Actions.

## Estrutura

```text
app.py            # dashboard Streamlit
main.py           # CLI
src/              # drone, simulator, database, visualizer
tests/            # testes unitários
```

## Limitações

Fórmulas conceituais; o banco `orbital_climate.db` é criado em tempo de execução e não é versionado.

## Autor

[Leonardo Damaceno](https://github.com/yanpefnsc)
