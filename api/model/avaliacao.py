"""Tabela que guarda o histórico de avaliações feitas pelo modelo."""

from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from model.base import Base

DESCRICOES_RESULTADO = {
    0: "Sem indício de doença cardíaca",
    1: "Com indício de doença cardíaca",
}


class Avaliacao(Base):
    """Avaliação de um paciente: dados clínicos informados e resultado previsto pelo modelo.

    Por minimização de dados, a tabela não guarda nenhum identificador do paciente
    (nome, documento ou contato); cada registro é identificado apenas por um número sequencial.
    """

    __tablename__ = "avaliacao"

    id: Mapped[int] = mapped_column(primary_key=True)
    idade: Mapped[int]
    sexo: Mapped[str] = mapped_column(String(1))
    tipo_dor_toracica: Mapped[str] = mapped_column(String(3))
    pressao_repouso: Mapped[int]
    colesterol: Mapped[int]
    glicemia_jejum_alta: Mapped[bool]
    ecg_repouso: Mapped[str] = mapped_column(String(6))
    freq_cardiaca_max: Mapped[int]
    angina_exercicio: Mapped[bool]
    depressao_st: Mapped[float]
    inclinacao_st: Mapped[str] = mapped_column(String(4))
    resultado: Mapped[int]
    probabilidade: Mapped[float | None]
    data_avaliacao: Mapped[datetime] = mapped_column(default=datetime.now)

    @property
    def descricao_resultado(self) -> str:
        """Texto que descreve a classe prevista pelo modelo."""
        return DESCRICOES_RESULTADO[self.resultado]
