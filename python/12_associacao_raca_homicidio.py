# -*- coding: utf-8 -*-
# Parte 2 - Associação entre raça/cor e homicídio
# A mesma análise está reunida no arquivo de entrega da Parte 2.

from parte2_comum import ALFA, opcoes_da_etapa

import numpy as np
import pandas as pd
from scipy import stats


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


if __name__ == "__main__":
    dados, saida = opcoes_da_etapa("Parte 2 - Associação entre raça/cor e homicídio")
    resultado = associacao(dados, saida)
    print(pd.Series(resultado).to_string())
