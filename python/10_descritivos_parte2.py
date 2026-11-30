# -*- coding: utf-8 -*-
# Parte 2 - Descrição dos óbitos
# A mesma análise está reunida no arquivo de entrega da Parte 2.

from parte2_comum import COR, MEIOS, classes_idade, opcoes_da_etapa, salvar_figura

import matplotlib.pyplot as plt
import pandas as pd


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


if __name__ == "__main__":
    dados, saida = opcoes_da_etapa("Parte 2 - Descrição dos óbitos")
    vitimas = dados.loc[dados["homicidio"]]
    descritivos(dados, vitimas, saida)
