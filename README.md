# 📦 StairWhey — Análise Logística e Impacto Climático

Projeto de análise de dados ponta a ponta (Python + SQL Server + Power BI) desenvolvido para investigar os gargalos de entrega, o custo de frete e a real influência do clima nos atrasos logísticos da **StairWhey**.

## 🎯 Objetivo
Identificar as causas raiz dos atrasos de entrega e estruturar recomendações acionáveis para **reduzir o atraso médio em até 30%**, otimizando o cumprimento de SLA e a alocação de transportadoras.

## 🛠️ Stack & Arquitetura
* **Ingestão e Tratamento (Python):** `pandas`, `numpy` e integração com a API **Open-Meteo** para enriquecimento com dados históricos de precipitação, vento e temperatura.
* **Modelagem e Qualidade (SQL Server):** View `vw_pedidos_clima` com regras de classificação de rotas (SLA), faixas de valor de pedido, variáveis climáticas e cálculo direto de atraso e possíveis extravios (`7+ dias` de atraso) via `DATEDIFF`, evitando dependência de colunas brutas com ruído.
* **Visualização (Power BI):** Dashboard executivo em duas visões (`Resumido` e `Climática`) com filtros dinâmicos por transportadora, cidade, estado, fatores climáticos (precipitação, vento e temperatura), faixa de valor e mês.

## 📊 Visão Geral dos Resultados
* **Total de Pedidos:** 4.000
* **Cumprimento de SLA:** 63,6%
* **Média de Dias de Atraso:** 3 dias
* **Custo Total de Frete:** R$ 116.646,36 (média de R$ 30,87 por pedido)
* **Frete sobre Receita:** 13,9%
* **Composição dos Atrasos (1.247 pedidos):**
  * **Atraso padrão (1 a 6 dias):** 88,61%
  * **Possíveis extravios (7+ dias):** 11,39%

---

## 💡 Principais Insights e Perguntas de negócio respondidas

### 1. A chuva explica os atrasos de forma generalizada?
R. De forma generalizada, não. Embora existam pequenas oscilações associadas ao clima (chuva, vento e temperatura), o fator climático não explica o atraso por si só. Mesmo em dias sem chuva, com vento fraco e temperatura normal, o cumprimento de SLA permanece na mesma faixa padrão e atraso médio de 3 dias. O principal gargalo é **operacional / SLAs curtos**.

### 2. Qual transportadora oferece o melhor equilíbrio custo × prazo?
* **No cenário geral:** a **MotoFlash** apresenta o melhor custo-benefício (65,6% de SLA com frete médio de **R$ 29,63**, o menor entre as quatro), seguida de perto pela **CargaForte** (65,3% de SLA, porém com um alto frete médio: **R$ 31,60**).
* **Por região (oportunidade de otimização):** a melhor escolha varia conforme a praça. Em **Campinas**, a **MotoFlash** tem o melhor desempenho e ainda é subutilizada; em **Belo Horizonte**, a **LogRapida** entrega melhor eficiência. Transportadoras com pior custo-benefício ainda concentram grande volume em regiões onde não são competitivas (ex.: **ExpressSul**, com 61,8% de SLA e 1.143 pedidos).

### 3. Em quais rotas ou faixas de valor o frete corrói a margem?
* **Por rota:** rotas críticas (`8d+`) tendem a apresentar fretes mais elevados, seguido de rotas curtas. Entretanto, a % de frete entre as rotas é bem parecida.
* **Por valor de pedido:** pedidos **abaixo de R$ 99** têm mais de **25% da receita** consumida pelo frete (Além de concentrar o maior número de extravios). Quanto maior o ticket médio, menor o peso percentual do frete sobre a receita — estratégias de combos, kits ou frete grátis acima de um valor mínimo tendem a melhorar a margem imediatamente.
* A empresa precisa avaliar também os extravios com as transportadoras, ainda é pago integralmente o valor do frete mesmo em casos de atrasos extremamente longos.

### 4. Como reduzir o atraso médio em 30%?
1. **Recalibração de SLA:** Quando separamos os extravios do resto dos atrasos, temos 2 dias de atraso médio, independente da transportadora, rota, estado, condições climáticas e etc. Ajustar o SLA médio em **+2 dias** para alinhar a promessa de entrega à realidade operacional e estabilizar o indicador de cumprimento.
2. **Redistribuição regional de transportadoras:** direcionar o volume de pedidos em cada estado/cidade para a transportadora com melhor relação entre SLA cumprido e custo de frete naquela praça.

## 📁 Estrutura do Repositório

```text
## 📁 Estrutura do Repositório

```text
StairWhey/
└── projeto-logistica/
    ├── BI/
    ├── SQL/
    ├── Script geração de dados/
    ├── assets/
    ├── data/
    └── notebooks/
```
## 🖼️ Telas do Dashboard

### Visão Resumida
![Visão Resumida](./projeto-logistica/assets/dashboard_resumido.png)

### Visão Climática
![Visão Climática](./projeto-logistica/assets/dashboard_analises_climaticas.png)

---


## 📬 Contato

- GitHub: https://github.com/Kaue-Machado-04
- LinkedIn: https://br.linkedin.com/in/kau%C3%AA-machado-de-jesus-856b4622a
