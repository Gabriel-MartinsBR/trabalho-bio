# Homicídios, juventude e raça/cor em Alagoas

Trabalho de Bioestatística, Enunciado nº 2. Medicina, turma 101, Universidade Federal do Triângulo Mineiro (UFTM), 2026/2. Professora Ana Paula Fernandes.

**Integrantes** — Gabriel Martins (d202510498), Hadassah Teodoro (d202520450) e Ruanytha Miranda (d202520419).

## Arquivos de entrega

| Parte | Arquivo | Conteúdo |
| --- | --- | --- |
| 1 | [Script Python revisado](entrega/Parte1_Gabriel_Hadassah_Ruanytha.py) | Conferência, tratamento e descrição inicial da base. |
| 2 | [Relatório em PDF](entrega/Parte2_Gabriel_Hadassah_Ruanytha.pdf) | Oito páginas de relatório, além do anexo com o script completo. |
| 2 | [Script Python](entrega/Parte2_Gabriel_Hadassah_Ruanytha.py) | Reproduz as tabelas, os gráficos e os testes do relatório. |

## Base e pergunta do trabalho

Usamos a versão preliminar do SIM/DATASUS referente a óbitos não fetais de residentes em Alagoas em 2025. O arquivo `DOAL2025.dbc` foi baixado em 23/09/2026. A [proveniência da base](dados/proveniencia_original.json) registra a origem e as verificações da cópia.

A Parte 1 conferiu 22.936 registros e 87 variáveis. Os números de controle foram 1.107 homicídios em todas as idades, 1.365 óbitos de pessoas de 15 a 29 anos por qualquer causa, 832 homicídios por arma de fogo e 12 homicídios com raça/cor ignorada ou em branco.

A Parte 2 investiga a associação entre raça/cor e homicídio entre homens de 15 a 29 anos que morreram. Também analisa a correlação municipal entre escolaridade e homicídios e compara a distribuição da idade das vítimas segundo o meio empregado.

## Como reproduzir

Na raiz do repositório, com Python 3.12:

```powershell
python -m pip install -r requirements.txt
python entrega/Parte1_Gabriel_Hadassah_Ruanytha.py
python entrega/Parte2_Gabriel_Hadassah_Ruanytha.py
```

O script da Parte 1 usa os arquivos originais da pasta `dados/` e gera `dados/DOAL2025_tratado.csv`. Como essa base tratada já está no repositório, o script da Parte 2 também pode ser executado diretamente. O arquivo `dados/parte2/resultados_testes.csv` reúne os resultados dos três testes.

## Organização do projeto

| Pasta | Conteúdo |
| --- | --- |
| `dados/` | Bases do SIM, conferências, tabelas e histograma da Parte 1. |
| `dados/parte2/tabelas/` | Tabelas descritivas, municipais, de associação e de comparação. |
| `dados/parte2/graficos/` | Histograma geral, dispersão municipal, boxplot e histogramas por meio empregado. |
| `python/` | Scripts separados por etapa. As etapas 01 a 09 são da Parte 1 e as etapas 10 a 13 são da Parte 2. |
| `entrega/` | Script completo de cada parte e relatório em PDF com anexo. |

O [guia de execução por etapas](LEIA_ME.md) mostra os comandos e as saídas de cada script.

## Declaração de uso de inteligência artificial

**Usamos IA neste trabalho.** Na Parte 1, o Claude auxiliou no rascunho do tratamento das variáveis. O ChatGPT, por meio do Codex, ajudou a revisar a codificação, corrigir os caminhos dos arquivos, organizar os scripts e conferir os resultados. Na revisão, foram corrigidos o tratamento das unidades de idade e dos códigos ignorados e a descrição das variáveis.

Na Parte 2, pedimos ao ChatGPT/Codex apoio para elaborar e executar a análise em Python, conferir os resultados e elaborar o relatório. Durante a revisão, foram conferidos os denominadores das proporções, a permutação do teste de Spearman e as aproximações usadas no cálculo do poder. Os resultados foram obtidos com a mesma cópia do SIM usada na Parte 1.

> Declaro que compreendo todo o código que estou entregando e que sou capaz de explicá-lo oralmente.

Declaração confirmada pelos três integrantes para as duas partes.
