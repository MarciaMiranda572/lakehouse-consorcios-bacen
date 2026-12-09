
# Lakehouse de Inteligência Financeira de Consórcios

## 1. Sobre o projeto

Projeto de Engenharia de Dados aplicado ao mercado financeiro e de consórcios, utilizando dados públicos do Banco Central do Brasil (BACEN).

A solução contempla ingestão, armazenamento, transformação, qualidade de dados, orquestração e visualização de indicadores financeiros.

## 2. Objetivo

Construir uma arquitetura Lakehouse para análise da taxa SELIC, permitindo acompanhar indicadores econômicos e realizar simulações teóricas de rendimentos financeiros.

## 3. Perguntas de negócio

- Qual foi a SELIC acumulada em 2025?
- Como a SELIC evoluiu mensalmente?
- Qual foi a taxa média diária?
- Qual seria o rendimento estimado de diferentes valores aplicados?
- Os dados processados apresentam integridade e consistência?

## 4. Fonte de dados

Banco Central do Brasil — Sistema Gerenciador de Séries Temporais (SGS).

- Série: 11 — SELIC
- Período: janeiro a dezembro de 2025
- Formato de origem: JSON
- Total de registros processados: 252
- Unidade da série: pendente de confirmação documental

API:
https://api.bcb.gov.br/dados/serie/bcdata.sgs.11/dados

## 5. Tecnologias utilizadas

- Python
- Visual Studio Code
- Databricks Free Edition
- Databricks CLI
- Unity Catalog
- PySpark
- SQL
- Delta Lake
- Databricks Jobs
- Databricks AI/BI Dashboards
- Git e GitHub
- Microsoft Excel

## 6. Arquitetura da solução

```mermaid
flowchart TD
    A[API BACEN] --> B[Python - VS Code]
    B --> C[Arquivo JSON]
    C --> D[Unity Catalog - Landing]
    D --> E[Bronze]
    E --> F[Silver]
    F --> G[Gold]
    G --> H[Data Quality]
    H --> I[Dashboard Executivo]
    G --> J[Indicadores Financeiros]
    B --> K[Pipeline Local e Excel]
```

A arquitetura é híbrida. A extração da API é realizada localmente pelo VS Code, seguida do envio dos dados ao Databricks.

O processamento das camadas Bronze, Silver, Gold e Data Quality é orquestrado pelo Databricks Jobs.

## 7. Arquitetura Medalhão

### Bronze

Armazenamento dos dados brutos provenientes da API BACEN.

Tabela:
- consorcios.bronze.selic_raw

### Silver

Tratamento, padronização, conversão de tipos e organização dos dados.

Tabela:
- consorcios.silver.selic_tratada

### Gold

Consolidação dos indicadores financeiros e simulações de rendimentos.

Tabelas:
- consorcios.gold.selic_mensal
- consorcios.gold.selic_anual
- consorcios.gold.simulacao_rendimentos

## 8. Notebooks

| Notebook | Finalidade |
|---|---|
| 01_extracao_api | Código de extração da API |
| 02_bronze_selic | Ingestão dos dados brutos |
| 03_silver_selic | Tratamento e transformação |
| 04_gold_indicadores | Indicadores financeiros |
| 05_data_quality | Testes de qualidade |

## Ambiente do Databricks e portabilidade

O `databricks.yml` referencia os notebooks por caminhos relativos. Escolha um workspace e autentique a CLI com um perfil local que tenha permissão para implantar o Bundle e executar o job. O Bundle não provisiona o Unity Catalog, o volume de entrada ou o SQL warehouse.

- **Unity Catalog:** prepare o catálogo `consorcios`, os schemas `bronze`, `silver` e `gold` e o volume `consorcios.bronze.landing`. A identidade do job precisa de acesso ao volume e de permissões para ler e gravar as tabelas usadas pelo pipeline. Para adotar outro catálogo, ajuste em conjunto o SQL, os caminhos `/Volumes/...` dos notebooks e as fontes Lakeview.
- **Entrada e período:** `01_extracao_api.ipynb` consulta o SGS e prepara os arquivos de entrada fora do job. Com os dados no volume, o notebook Bronze produz `consorcios.bronze.selic_raw` e a tabela por série `consorcios.bronze.serie_11_raw` usada pela Silver. Apesar dos parâmetros do job, há referências fixas à série 11 e ao ano de 2025 nos notebooks. Outros períodos ou séries exigem revisar ingestão, transformações e regras de qualidade.
- **Dashboard:** importe a definição Lakeview, selecione um SQL warehouse do seu workspace e conceda acesso às tabelas Gold. Para personalizar um rascunho pela CLI, forneça localmente `BACEN_DATABRICKS_PROFILE` e `BACEN_DASHBOARD_ID`. As credenciais ficam na configuração local da CLI.
- **Validação:** os resultados de qualidade e a captura do dashboard registram a execução original. Os caminhos e arquivos desta versão foram revisados estaticamente. A implantação em outro workspace ainda precisa ser validada.

## 9. Qualidade dos dados

Foram implementados 14 testes de validação, contemplando:

- Integridade entre Bronze e Silver
- Quantidade de registros
- Datas duplicadas
- Valores nulos
- Taxas inválidas
- Período de referência
- Consistência mensal e anual
- Validação das simulações financeiras

Resultado:

- Testes executados: 14
- Testes aprovados: 14
- Testes reprovados: 0
- Taxa de aprovação: 100%

## 10. Orquestração

Job: JOB_Lakehouse_Consorcios_BACEN

Fluxo de execução:

Bronze → Silver → Gold → Data Quality

Última execução validada:

- Data: 08/12/2026
- Tempo: 1 minuto e 46 segundos
- Tarefas concluídas: 4 de 4
- Status: Succeeded

## 11. Indicadores obtidos

| Indicador | Resultado |
|---|---:|
| SELIC acumulada em 2025 | 14,32% |
| Dias úteis processados | 252 |
| Taxa média diária | 0,0531% |

Os resultados correspondem aos cálculos implementados no projeto, sujeitos à confirmação da unidade oficial da série.

## 12. Dashboard executivo

Inteligência Financeira de Consórcios — Monitor BACEN 2025.

O painel contempla:

- Indicadores financeiros
- Evolução mensal da SELIC
- Simulações de rendimentos
- Detalhamento dos valores aplicados
- Filtro por ano
- Identidade visual personalizada em preto e rosa

A definição Lakeview e uma captura do dashboard acompanham o projeto.

## 13. Versionamento

Projeto versionado com Git e GitHub.

Os notebooks e a configuração do dashboard foram enviados à branch main.

## 14. Próximas evoluções

- Automatização da extração externa
- Ingestão incremental
- Parametrização de períodos
- Inclusão de IPCA e outros indicadores
- Monitoramento automatizado
- Ampliação das análises aplicadas a consórcios

## 15. Aplicabilidade ao negócio

A solução demonstra como a Engenharia de Dados pode apoiar a análise financeira, a gestão de recursos e a tomada de decisões no mercado de consórcios.

Os rendimentos apresentados são simulações teóricas e não representam rendimentos efetivos dos grupos de consórcio.

## 16. Autora

Márcia Souza Melo

Profissional do mercado financeiro e de consórcios, com experiência em gestão de operações, processos, controles internos e desenvolvimento em Engenharia de Dados.

Projeto desenvolvido para fins educacionais e portfólio profissional.

## Validação externa dos indicadores financeiros

Os resultados calculados na camada Gold foram
confrontados com a série oficial SGS 4390 do
Banco Central do Brasil.

### Resultados da validação

- Período: janeiro a dezembro de 2025.
- Meses analisados: 12.
- Meses aprovados: 12.
- Aderência mensal: 100%.
- Critério: arredondamento para duas casas decimais.
- Testes internos de Data Quality: 14 de 14 aprovados.
- Registros processados: 252.
- SELIC acumulada anual calculada: 14,3242%.

### Conclusão

Os indicadores mensais produzidos pelo Lakehouse
apresentaram aderência integral aos valores
mensais divulgados pelo Banco Central do Brasil,
considerando a precisão da série oficial.

Fonte: Banco Central do Brasil - SGS 4390.
## 17. Dashboard Executivo

O dashboard apresenta os principais indicadores
financeiros da SELIC de 2025, processados por meio
da arquitetura Lakehouse no Databricks.

![Dashboard Executivo BACEN 2025](dashboard_bacen_2025.png)

### Principais resultados

- SELIC acumulada anual: 14,3242%.
- Registros processados: 252.
- Testes de qualidade: 14 de 14 aprovados.
- Aderência mensal à série oficial BACEN: 100%.
- Simulações financeiras de R$ 100 mil a R$ 10 milhões.

