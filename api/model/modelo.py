"""Carga e uso do modelo de machine learning embarcado na API."""

import hashlib
from pathlib import Path

import joblib
import numpy as np
import pandas as pd


class ModeloInvalidoError(RuntimeError):
    """Indica que o arquivo do modelo não pode ser carregado com segurança."""


class Modelo:
    """Encapsula o pipeline treinado no notebook (pré-processamento e classificador)."""

    CLASSE_POSITIVA = 1

    def __init__(self, pipeline) -> None:
        self._pipeline = pipeline

    @classmethod
    def carregar(cls, caminho_modelo: Path, caminho_hash: Path) -> "Modelo":
        """Carrega o modelo do disco depois de conferir a integridade do arquivo.

        Arquivos joblib e pickle podem executar código ao serem abertos. Por isso, o arquivo
        só é carregado se o seu hash SHA-256 for igual ao hash registrado no repositório.
        """
        cls.verificar_integridade(caminho_modelo, caminho_hash)
        return cls(joblib.load(caminho_modelo))

    @staticmethod
    def calcular_hash(caminho: Path) -> str:
        """Calcula o hash SHA-256 do arquivo informado."""
        return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()

    @classmethod
    def verificar_integridade(cls, caminho_modelo: Path, caminho_hash: Path) -> None:
        """Lança ModeloInvalidoError se o arquivo do modelo estiver ausente ou alterado."""
        if not Path(caminho_modelo).is_file() or not Path(caminho_hash).is_file():
            raise ModeloInvalidoError("Arquivo do modelo ou arquivo de hash não encontrado.")
        hash_registrado = Path(caminho_hash).read_text(encoding="utf-8").strip()
        if cls.calcular_hash(caminho_modelo) != hash_registrado:
            raise ModeloInvalidoError(
                "O hash do arquivo do modelo é diferente do hash registrado. "
                "Se a troca do modelo foi intencional, atualize o arquivo .sha256 e rode o PyTest."
            )

    def prever(self, X: pd.DataFrame) -> np.ndarray:
        """Devolve a classe prevista para cada registro (0 = sem doença, 1 = com doença)."""
        return self._pipeline.predict(X)

    def prever_probabilidade(self, X: pd.DataFrame) -> np.ndarray | None:
        """Devolve a probabilidade da classe positiva, se o classificador oferecer esse recurso."""
        if not hasattr(self._pipeline, "predict_proba"):
            return None
        indice_classe_positiva = list(self._pipeline.classes_).index(self.CLASSE_POSITIVA)
        return self._pipeline.predict_proba(X)[:, indice_classe_positiva]
