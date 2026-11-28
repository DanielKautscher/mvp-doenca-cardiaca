"""Carga dos dados usados para avaliar o modelo."""

from pathlib import Path

import pandas as pd


class Carregador:
    """Lê os arquivos do conjunto de teste exportados pelo notebook."""

    @staticmethod
    def carregar_conjunto_de_teste(
        caminho_X: Path, caminho_y: Path
    ) -> tuple[pd.DataFrame, pd.Series]:
        """Devolve os atributos (X) e as classes reais (y) do conjunto de teste."""
        X = pd.read_csv(caminho_X)
        y = pd.read_csv(caminho_y).squeeze("columns")
        return X, y
