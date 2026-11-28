"""Avaliação de desempenho do modelo de machine learning."""

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

from model.modelo import Modelo


class Avaliador:
    """Mede o desempenho de um modelo e o confronta com os requisitos estabelecidos."""

    @staticmethod
    def avaliar(modelo: Modelo, X: pd.DataFrame, y: pd.Series) -> dict[str, float]:
        """Calcula acurácia, precisão, recall e F1, com a classe 1 (com doença) como positiva."""
        previsoes = modelo.prever(X)
        return {
            "acuracia": accuracy_score(y, previsoes),
            "precisao": precision_score(y, previsoes, zero_division=0),
            "recall": recall_score(y, previsoes, zero_division=0),
            "f1": f1_score(y, previsoes, zero_division=0),
        }

    @staticmethod
    def listar_requisitos_nao_atendidos(
        metricas: dict[str, float], requisitos: dict[str, float]
    ) -> list[str]:
        """Devolve os nomes das métricas que ficaram abaixo do mínimo exigido."""
        return [nome for nome, minimo in requisitos.items() if metricas[nome] < minimo]
