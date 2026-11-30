# -*- coding: utf-8 -*-
# Parte 2 - Correlação municipal
# A mesma análise está reunida no arquivo de entrega da Parte 2.

from parte2_comum import ALFA, COR, opcoes_da_etapa, salvar_figura

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats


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


if __name__ == "__main__":
    dados, saida = opcoes_da_etapa("Parte 2 - Correlação municipal")
    resultado = correlacao(dados, saida)
    print(pd.Series(resultado).to_string())
