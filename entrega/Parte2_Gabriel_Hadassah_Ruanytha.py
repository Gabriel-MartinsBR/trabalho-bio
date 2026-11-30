# -*- coding: utf-8 -*-
# Nome(s): Gabriel Martins, Hadassah Teodoro e Ruanytha Miranda - Turma 101.
# Matrícula(s): d202510498, d202520450 e d202520419, respectivamente.
# Enunciado n: 2
#
# DECLARAÇÃO DE USO DE INTELIGÊNCIA ARTIFICIAL
# Usei ferramenta de IA neste trabalho? ( ) Não (X) Sim.
# Ferramenta: ChatGPT, por meio do Codex.
# Uso: elaboração e execução do script, conferência das tabelas e dos testes,
# geração dos gráficos e redação do relatório da Parte 2.
# Pedido: continuar a Parte 1 em Python com a base original e aplicar o
# retorno da professora à documentação.
# Correções durante a revisão assistida: conferência dos denominadores,
# uso de permutação em Spearman e identificação das aproximações de poder.
#
# Declaro que compreendo todo o código que estou entregando e que sou capaz
# de explicá-lo oralmente.
# Declaração confirmada pelos três integrantes.
#
# Fonte: SIM/DATASUS, dados preliminares de 2025, download em 23/09/2026.
# Execução: python entrega/Parte2_Gabriel_Hadassah_Ruanytha.py
# O script usa dados/DOAL2025_tratado.csv, produzido na Parte 1.
# Pode-se passar outro caminho com --base e escolher a saída com --saida.
# As tabelas e os gráficos são gravados em subpastas da saída.

import argparse
import sys
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy import stats


RAIZ = Path(__file__).resolve().parent.parent
CSV_NO_ZIP = "trabalho-bio-main/dados/DOAL2025_tratado.csv"
ALFA = 0.05
MEIOS = ["Arma de fogo", "Objeto cortante", "Outros"]
FONTE = "Fonte: SIM/DATASUS, 2025 preliminar. Download em 23/09/2026."
COR = "#22687b"


def ler_base(caminho):
    # Reaproveito a limpeza conferida na Parte 1 e conto as ausências por bloco.
    # A entrada pode ser o CSV tratado ou o ZIP original do projeto.
    if caminho.suffix.lower() == ".zip":
        with ZipFile(caminho) as pacote, pacote.open(CSV_NO_ZIP) as arquivo:
            dados = pd.read_csv(arquivo, dtype={"CODMUNRES": str, "ESC": str})
    else:
        dados = pd.read_csv(caminho, dtype={"CODMUNRES": str, "ESC": str})
    if not dados["homicidio"].isin([True, False]).all():
        raise ValueError("Há classificação ausente ou inválida de homicídio.")
    dados["homicidio"] = dados["homicidio"].astype(bool)
    return dados


def salvar_figura(figura, caminho):
    figura.text(0.10, 0.025, FONTE, fontsize=8, color="#374b54")
    figura.savefig(caminho, dpi=210, facecolor="white")
    plt.close(figura)


def classes_idade(idades):
    # Limites de cinco em cinco anos, sempre cobrindo a maior idade observada.
    ultimo_limite = (int(max(idades)) // 5 + 1) * 5
    return np.arange(0, ultimo_limite + 1, 5)


def preparar_saida(saida):
    (saida / "tabelas").mkdir(parents=True, exist_ok=True)
    (saida / "graficos").mkdir(parents=True, exist_ok=True)


def descritivos(dados, vitimas, saida):
    # Percentuais categóricos por coluna, incluindo ausências no denominador.
    grupos = {"Todos": dados, "Homicídios": vitimas, "Demais causas": dados[~dados["homicidio"]]}
    linhas = []
    variaveis = [
        ("sexo", ["Masculino", "Feminino", "Ignorado"]),
        ("raca", ["Branca", "Preta", "Amarela", "Parda", "Indígena", "Ignorado"]),
        ("escolaridade", ["Nenhuma", "1 a 3 anos", "4 a 7 anos", "8 a 11 anos",
                          "12 anos ou mais", "Ignorado"]),
        ("local_obito", ["Hospital", "Outro estabelecimento de saúde", "Domicílio",
                         "Via pública", "Outros", "Ignorado"]),
    ]
    for campo, categorias in variaveis:
        for categoria in categorias:
            linha = {"variavel": campo, "categoria": categoria}
            for nome, grupo in grupos.items():
                frequencia = int(grupo[campo].fillna("Ignorado").eq(categoria).sum())
                linha[nome + " n"] = frequencia
                linha[nome + " %"] = 100 * frequencia / len(grupo)
            linhas.append(linha)
    pd.DataFrame(linhas).to_csv(saida / "tabelas" / "tabela1_categorias.csv", index=False)
    idades = pd.DataFrame({
        nome: pd.Series({"n válido": grupo["idade_anos"].count(),
                        "n ausente": grupo["idade_anos"].isna().sum(),
                        "Q1": grupo["idade_anos"].quantile(0.25),
                        "Mediana": grupo["idade_anos"].median(),
                        "Q3": grupo["idade_anos"].quantile(0.75)})
        for nome, grupo in grupos.items()
    })
    idades.to_csv(saida / "tabelas" / "tabela1_idade.csv")
    meios = vitimas["meio"].value_counts().reindex(MEIOS, fill_value=0)
    print("Controles da Parte 1:", len(dados), len(vitimas),
          dados["idade_anos"].between(15, 29).sum(),
          meios["Arma de fogo"], vitimas["raca"].isna().sum())
    # Saída: 22936 óbitos, 1107 homicídios, 1365 óbitos de 15 a 29 anos,
    # 832 homicídios por arma de fogo e 12 com raça/cor ausente.
    print("Meio empregado:", meios.to_dict())
    print(idades.to_string())

    fig, ax = plt.subplots(figsize=(7.5, 3.55))
    fig.subplots_adjust(left=0.12, right=0.98, top=0.87, bottom=0.23)
    idades_vitimas = vitimas["idade_anos"].dropna()
    classes = classes_idade(idades_vitimas)
    ax.hist(idades_vitimas, bins=classes, color=COR, edgecolor="white")
    ax.set(xlabel="Idade ao óbito (anos completos)", ylabel="Número de homicídios",
           xlim=(0, classes[-1]), xticks=classes[::2])
    ax.set_title("Idade ao óbito por homicídio", loc="left", fontweight="bold")
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.24)
    salvar_figura(fig, saida / "graficos" / "figura1_idade_homicidios.png")


def correlacao(dados, saida):
    # ESC: 1 = nenhuma, 2 = 1 a 3, 3 = 4 a 7, 4 = 8 a 11, 5 = 12 ou mais.
    # São 3.066 brancos e 1.801 códigos 9; ficam fora só do denominador escolar.
    # Uma escolaridade ignorada não é evidência de 8 anos ou mais.
    dados_mun = dados.assign(esc_valida=dados["ESC"].isin(list("12345")),
                             esc_ate_7=dados["ESC"].isin(list("123")))
    municipios = dados_mun.groupby("CODMUNRES").agg(
        obitos=("homicidio", "size"), homicidios=("homicidio", "sum"),
        esc_valida=("esc_valida", "sum"), esc_ate_7=("esc_ate_7", "sum"),
    )
    print("Municípios abaixo de 30 óbitos:",
          municipios.loc[municipios["obitos"].lt(30), "obitos"].to_dict())
    elegiveis = municipios.loc[municipios["obitos"].ge(30)].copy()
    print("Municípios elegíveis sem escolaridade válida:", elegiveis["esc_valida"].eq(0).sum())
    pares = elegiveis.loc[elegiveis["esc_valida"].gt(0)].copy()
    pares["pct_homicidio"] = 100 * pares["homicidios"] / pares["obitos"]
    pares["pct_ate_7"] = 100 * pares["esc_ate_7"] / pares["esc_valida"]
    pares["cobertura_esc"] = 100 * pares["esc_valida"] / pares["obitos"]
    pares.to_csv(saida / "tabelas" / "tabela2_municipios.csv")
    print("Somas dos municípios analisados:", pares.iloc[:, :4].sum().to_dict())
    print("Amplitude e mediana municipais:")
    print(pares[["obitos", "pct_homicidio", "pct_ate_7", "cobertura_esc"]]
          .agg(["min", "median", "max"]).to_string())

    x = pares["pct_ate_7"].to_numpy()
    y = pares["pct_homicidio"].to_numpy()
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    fig.subplots_adjust(left=0.12, right=0.97, top=0.89, bottom=0.22)
    ax.scatter(x, y, s=32, alpha=0.72, c=COR, linewidth=0)
    ax.set(xlabel="Óbitos com até 7 anos de estudo entre os informados (%)",
           ylabel="Homicídios entre todos os óbitos (%)")
    ax.set_title("Escolaridade e homicídios por município", loc="left", fontweight="bold")
    ax.set_axisbelow(True)
    ax.grid(alpha=0.22)
    salvar_figura(fig, saida / "graficos" / "figura2_municipios.png")

    # A dispersão tem valores extremos, vários zeros e tendência descendente
    # pouco definida. Spearman trabalha com postos; Pearson seria mais sensível
    # aos extremos e testaria especificamente um padrão linear.
    rho = float(stats.spearmanr(x, y).statistic)
    n = len(pares)
    rng = np.random.default_rng(2026)
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    rx = (rx - rx.mean()) / np.linalg.norm(rx - rx.mean())
    ry = (ry - ry.mean()) / np.linalg.norm(ry - ry.mean())
    # Em cada permutação, refaço o pareamento dos postos sob a hipótese nula.
    # O teste bilateral conta valores absolutos ao menos tão extremos quanto |rho|.
    permutacoes = 19999
    extremos = sum(abs(rx @ rng.permutation(ry)) >= abs(rho) - 1e-12
                   for _ in range(permutacoes))
    p = (extremos + 1) / (permutacoes + 1)

    # IC percentil reamostrando municípios inteiros, com reposição.
    indices = rng.integers(n, size=(4999, n))
    rx_boot = stats.rankdata(x[indices], axis=1)
    ry_boot = stats.rankdata(y[indices], axis=1)
    rx_boot -= rx_boot.mean(axis=1, keepdims=True)
    ry_boot -= ry_boot.mean(axis=1, keepdims=True)
    rhos = np.sum(rx_boot * ry_boot, axis=1) / (
        np.linalg.norm(rx_boot, axis=1) * np.linalg.norm(ry_boot, axis=1))
    ic = np.quantile(rhos, [0.025, 0.975])

    # Poder aproximado por Fisher z, conforme a aproximação para correlação
    # do guia. É uma referência para |rho|, não o poder exato da permutação.
    t_critico = stats.t.isf(ALFA / 2, df=n - 2)
    r_critico = t_critico / np.sqrt(t_critico**2 + n - 2)
    z_critico = np.arctanh(r_critico)
    z_efeito = np.arctanh(abs(rho)) + abs(rho) / (2 * (n - 1))
    escala = np.sqrt(n - 3)
    poder = stats.norm.sf((z_critico - z_efeito) * escala)
    poder += stats.norm.cdf((-z_critico - z_efeito) * escala)

    # Sensibilidade descritiva: repetir o coeficiente com preenchimento >= 70%.
    boa_cobertura = pares.loc[pares["cobertura_esc"].ge(70)]
    rho_sens = stats.spearmanr(boa_cobertura["pct_ate_7"],
                              boa_cobertura["pct_homicidio"]).statistic
    return {"n": n, "rho": rho, "IC inferior": ic[0], "IC superior": ic[1], "p": p,
            "rho²": rho**2, "poder": poder, "n com cobertura >= 70%": len(boa_cobertura),
            "rho com cobertura >= 70%": rho_sens}


def associacao(dados, saida):
    # 10.071 mulheres e 6 sexos ignorados ficam fora desse bloco.
    # Entre 12.859 homens, 4 idades ignoradas e 11.731 fora de 15–29
    # deixam 1.124 óbitos de homens jovens. Destes, 14 têm raça/cor
    # ausente, 5 indígena e 1 amarela. Só o contraste perde esses 20.
    jovens = dados.loc[dados["sexo"].eq("Masculino") & dados["idade_anos"].between(15, 29)]
    print("Raça/cor em homens de 15 a 29 anos:",
          jovens["raca"].fillna("Ignorado").value_counts().to_dict())
    recorte = jovens.loc[jovens["raca_grupo"].isin(["Negra", "Branca"])]
    tab = pd.crosstab(recorte["raca_grupo"], recorte["homicidio"])
    tab = tab.reindex(index=["Negra", "Branca"], columns=[True, False], fill_value=0)
    tab.columns = ["Homicídios", "Demais causas"]
    proporcoes = tab.div(tab.sum(axis=1), axis=0)
    resultado = stats.chi2_contingency(tab, correction=False)
    esperadas = pd.DataFrame(resultado.expected_freq, index=tab.index, columns=tab.columns)
    print("Associação — observadas e esperadas:")
    print(tab.to_string())
    print(esperadas.to_string())
    # A menor frequência esperada supera 5; uso Pearson sem correção de Yates.
    n = int(tab.to_numpy().sum())
    v = np.sqrt(resultado.statistic / n)
    critico = stats.chi2.isf(ALFA, df=resultado.dof)
    poder = stats.ncx2.sf(critico, df=resultado.dof, nc=n * v**2)
    a, b, c, d = tab.to_numpy().ravel()
    or_ = a * d / (b * c)
    erro_log_or = np.sqrt(np.sum(1 / tab.to_numpy()))
    ic = np.exp(np.log(or_) + stats.norm.ppf([0.025, 0.975]) * erro_log_or)
    tab.join(100 * proporcoes.add_suffix(" (%)")).to_csv(saida / "tabelas" / "tabela3_associacao.csv")
    esperadas.to_csv(saida / "tabelas" / "tabela3_esperadas.csv")
    p_negra, p_branca = proporcoes["Homicídios"]
    return {"n": n, "qui-quadrado": resultado.statistic, "gl": resultado.dof,
            "p": resultado.pvalue, "V": v, "poder": poder,
            "diferença pp": 100 * (p_negra - p_branca),
            "razão de proporções": p_negra / p_branca, "OR": or_,
            "IC OR inferior": ic[0], "IC OR superior": ic[1]}


def comparacao(vitimas, saida):
    amostras = [vitimas.loc[vitimas["meio"].eq(meio), "idade_anos"].dropna().to_numpy()
                for meio in MEIOS]
    tamanhos = np.array([len(idades) for idades in amostras])
    print("Homicídios fora da comparação por idade ou meio ausente:",
          len(vitimas) - tamanhos.sum())
    resumo = pd.DataFrame(
        [dict(n=len(a), DP=a.std(ddof=1), assimetria=stats.skew(a, bias=False),
              **dict(zip(["min", "Q1", "Mediana", "Q3", "max"],
                         np.quantile(a, [0, 0.25, 0.5, 0.75, 1]))))
         for a in amostras], index=MEIOS)
    resumo["IIQ"] = resumo["Q3"] - resumo["Q1"]
    resumo.to_csv(saida / "tabelas" / "tabela4_idade_por_meio.csv")
    print(resumo.to_string())

    fig, ax = plt.subplots(figsize=(7.5, 3.1))
    fig.subplots_adjust(left=0.23, right=0.97, top=0.86, bottom=0.25)
    caixas = ax.boxplot(amostras[::-1], orientation="horizontal", patch_artist=True,
                       medianprops={"color": "#173741", "linewidth": 2},
                       flierprops={"markersize": 3, "alpha": 0.6})
    for caixa in caixas["boxes"]:
        caixa.set_facecolor("#a4c9d2")
    classes = classes_idade(np.concatenate(amostras))
    ax.set(yticks=range(1, 4), yticklabels=MEIOS[::-1],
           xlabel="Idade ao óbito (anos completos)", xlim=(0, classes[-1]))
    ax.set_title("Idade das vítimas segundo o meio empregado", loc="left", fontweight="bold")
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.24)
    salvar_figura(fig, saida / "graficos" / "figura3_boxplot_meio.png")

    fig, eixos = plt.subplots(3, 1, sharex=True, sharey=True, figsize=(7.5, 5.0))
    fig.subplots_adjust(left=0.13, right=0.98, top=0.94, bottom=0.16, hspace=0.35)
    for ax, meio, idades in zip(eixos, MEIOS, amostras):
        # Porcentagem em cada meio para comparar formas apesar dos n diferentes.
        ax.hist(idades, bins=classes, weights=np.full(len(idades), 100 / len(idades)),
                color=COR, edgecolor="white")
        ax.set_title(meio, loc="left", fontsize=10)
        ax.set(xlim=(0, classes[-1]), xticks=classes[::2])
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.24)
    eixos[-1].set_xlabel("Idade ao óbito (anos completos)")
    fig.supylabel("Homicídios dentro de cada meio (%)", x=0.034, fontsize=10)
    salvar_figura(fig, saida / "graficos" / "figura4_histogramas_meio.png")

    # Histogramas com cauda à direita, dispersões diferentes (IIQ 13 a
    # 18,25 anos) e n desiguais. Usei Kruskal–Wallis em vez da ANOVA
    # clássica. A hipótese é sobre distribuições, pois as formas diferem.
    teste = stats.kruskal(*amostras)
    n = int(tamanhos.sum())
    k = len(amostras)
    epsilon2 = teste.statistic / (n - 1)
    # Aproximação do guia: ANOVA balanceada com n/k por grupo e f derivado
    # de epsilon² como aproximação de eta². Não é poder exato do teste em postos.
    f2 = epsilon2 / (1 - epsilon2)
    critico = stats.f.isf(ALFA, dfn=k - 1, dfd=n - k)
    poder = stats.ncf.sf(critico, dfn=k - 1, dfd=n - k, nc=n * f2)
    return {"n": n, "H": teste.statistic, "gl": k - 1, "p": teste.pvalue,
            "epsilon²": epsilon2, "f aproximado": np.sqrt(f2), "poder": poder}


def main():
    parser = argparse.ArgumentParser(description="Parte 2 — Homicídios, juventude e raça/cor")
    parser.add_argument("--base", type=Path, default=RAIZ / "dados" / "DOAL2025_tratado.csv",
                        help="CSV tratado da Parte 1 ou ZIP original trabalho-bio-main.zip")
    parser.add_argument("--saida", type=Path, default=RAIZ / "dados" / "parte2",
                        help="pasta das tabelas, resultados e gráficos")
    args = parser.parse_args()
    dados = ler_base(args.base)
    preparar_saida(args.saida)
    vitimas = dados.loc[dados["homicidio"]]
    print(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, NumPy {np.__version__}, "
          f"SciPy {scipy.__version__}, Matplotlib {matplotlib.__version__}")
    descritivos(dados, vitimas, args.saida)
    resultados = {
        "Correlação": correlacao(dados, args.saida),
        "Associação": associacao(dados, args.saida),
        "Comparação": comparacao(vitimas, args.saida),
    }
    pd.DataFrame(resultados).to_csv(args.saida / "resultados_testes.csv")
    for bloco, valores in resultados.items():
        print(bloco, pd.Series(valores).to_string(), sep="\n")
    print(f"Resultados salvos em {args.saida}")


# Diário de erros documentados durante a preparação da Parte 2.
# 1. ModuleNotFoundError: No module named 'scipy' ao importar as bibliotecas
#    no ambiente da análise. SciPy foi instalado e incluído em requirements.txt.
# 2. FileNotFoundError ao tentar gravar uma cópia do CSV em uma pasta
#    temporária de outro ambiente. A leitura passou a usar o CSV preservado
#    na pasta dados do projeto ou o arquivo dentro do ZIP original.
if __name__ == "__main__":
    main()
