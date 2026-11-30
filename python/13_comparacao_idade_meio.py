# -*- coding: utf-8 -*-
# Parte 2 - Comparação da idade por meio empregado
# A mesma análise está reunida no arquivo de entrega da Parte 2.

from parte2_comum import ALFA, COR, MEIOS, classes_idade, opcoes_da_etapa, salvar_figura

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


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


if __name__ == "__main__":
    dados, saida = opcoes_da_etapa("Parte 2 - Comparação da idade por meio empregado")
    vitimas = dados.loc[dados["homicidio"]]
    resultado = comparacao(vitimas, saida)
    print(pd.Series(resultado).to_string())
