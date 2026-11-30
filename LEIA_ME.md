# Guia de execução por etapas

## Estrutura do projeto

```text
trabalho-bio/
├── dados/
│   ├── DOAL2025.dbc, DOAL2025.dbf, DOAL2025.csv
│   ├── DOAL2025_tratado.csv
│   ├── homens_15_29_negra_branca.csv
│   ├── conferencias/
│   ├── graficos/
│   ├── tabelas/
│   └── parte2/
│       ├── graficos/
│       ├── tabelas/
│       └── resultados_testes.csv
├── python/
│   ├── 01_download_sim.py
│   ├── 02_processar_sim.py
│   ├── 03_conferencia_variaveis.py
│   ├── 04_dicionario_variaveis.py
│   ├── 05_tratamento_variaveis.py
│   ├── 06_numeros_controle.py
│   ├── 07_tabela_frequencias.py
│   ├── 08_histograma_idade.py
│   ├── 09_limitacoes_e_erros.py
│   ├── 10_descritivos_parte2.py
│   ├── 11_correlacao_municipal.py
│   ├── 12_associacao_raca_homicidio.py
│   ├── 13_comparacao_idade_meio.py
│   ├── parte2_comum.py
│   └── historico/
├── entrega/
│   ├── Parte1_Gabriel_Hadassah_Ruanytha.py
│   ├── Parte2_Gabriel_Hadassah_Ruanytha.py
│   └── Parte2_Gabriel_Hadassah_Ruanytha.pdf
├── LEIA_ME.md
├── README.md
└── requirements.txt
```

A partir da raiz do projeto, instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Parte 1

```powershell
python python/01_download_sim.py
python python/02_processar_sim.py
python python/03_conferencia_variaveis.py
python python/04_dicionario_variaveis.py
python python/05_tratamento_variaveis.py
python python/06_numeros_controle.py
python python/07_tabela_frequencias.py
python python/08_histograma_idade.py
python python/09_limitacoes_e_erros.py
```

As duas primeiras etapas aproveitam os arquivos originais já disponíveis em `dados/`. Com o CSV original disponível, o tratamento pode ser executado diretamente pela etapa 05. As etapas 06 a 08 usam a base tratada. A etapa 09 registra as limitações da base e o diário de erros.

## Parte 2

As etapas abaixo leem `dados/DOAL2025_tratado.csv` e funcionam independentemente umas das outras. As opções `--base` e `--saida` permitem indicar outros caminhos.

```powershell
python python/10_descritivos_parte2.py
python python/11_correlacao_municipal.py
python python/12_associacao_raca_homicidio.py
python python/13_comparacao_idade_meio.py
```

| Etapa | O que gera |
| --- | --- |
| 10 | Tabelas de características e idade dos óbitos e histograma da idade das vítimas. |
| 11 | Tabela dos municípios, gráfico de dispersão e resultado da correlação de Spearman. |
| 12 | Tabela com frequências observadas e esperadas e resultado do qui-quadrado. |
| 13 | Tabela de idade por meio empregado, boxplot, histogramas e resultado de Kruskal-Wallis. |

As tabelas ficam em `dados/parte2/tabelas/`, os gráficos em `dados/parte2/graficos/` e os resultados dos testes aparecem no terminal.

## Versões únicas para entrega

```powershell
python entrega/Parte1_Gabriel_Hadassah_Ruanytha.py
python entrega/Parte2_Gabriel_Hadassah_Ruanytha.py
```

Cada arquivo de entrega reúne as análises da sua parte. A execução da versão única da Parte 2 também gera `dados/parte2/resultados_testes.csv`. O [PDF da Parte 2](entrega/Parte2_Gabriel_Hadassah_Ruanytha.pdf) inclui o script completo no anexo.
