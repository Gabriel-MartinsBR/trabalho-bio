# -*- coding: utf-8 -*-
# Leitura da base e opções compartilhadas pelas etapas da Parte 2.

import argparse
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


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


def opcoes_da_etapa(descricao):
    parser = argparse.ArgumentParser(description=descricao)
    parser.add_argument("--base", type=Path, default=RAIZ / "dados" / "DOAL2025_tratado.csv",
                        help="CSV tratado da Parte 1 ou seu ZIP original")
    parser.add_argument("--saida", type=Path, default=RAIZ / "dados" / "parte2",
                        help="Pasta de saída das tabelas e dos gráficos")
    args = parser.parse_args()
    dados = ler_base(args.base)
    preparar_saida(args.saida)
    return dados, args.saida
