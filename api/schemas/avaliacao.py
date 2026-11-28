"""Esquemas de entrada e de saída das rotas de avaliação."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from model import Avaliacao

LIMITE_PADRAO_HISTORICO = 50
LIMITE_MAXIMO_HISTORICO = 200


class AvaliacaoSchema(BaseModel):
    """Dados clínicos de um paciente, necessários para a predição.

    As faixas de valores e as categorias aceitas são conferidas no servidor,
    e campos que não fazem parte do esquema são recusados.
    """

    model_config = ConfigDict(extra="forbid")

    idade: int = Field(ge=18, le=100, description="Idade, em anos", examples=[54])
    sexo: Literal["M", "F"] = Field(
        description="Sexo: M (masculino) ou F (feminino)", examples=["M"]
    )
    tipo_dor_toracica: Literal["TA", "ATA", "NAP", "ASY"] = Field(
        description="Tipo de dor torácica: TA (angina típica), ATA (angina atípica), "
        "NAP (dor não anginosa) ou ASY (assintomático)",
        examples=["NAP"],
    )
    pressao_repouso: int = Field(
        ge=60, le=260, description="Pressão arterial em repouso, em mm Hg", examples=[135]
    )
    colesterol: int = Field(
        ge=50, le=700, description="Colesterol sérico, em mg/dL", examples=[240]
    )
    glicemia_jejum_alta: bool = Field(
        description="Glicemia de jejum acima de 120 mg/dL", examples=[False]
    )
    ecg_repouso: Literal["Normal", "ST", "LVH"] = Field(
        description="Eletrocardiograma em repouso: Normal, ST (alteração da onda ST-T) "
        "ou LVH (hipertrofia ventricular esquerda)",
        examples=["Normal"],
    )
    freq_cardiaca_max: int = Field(
        ge=40, le=230, description="Frequência cardíaca máxima atingida, em bpm", examples=[140]
    )
    angina_exercicio: bool = Field(description="Angina induzida por exercício", examples=[False])
    depressao_st: float = Field(
        ge=-5, le=10, description="Oldpeak: depressão do segmento ST no exercício", examples=[1.0]
    )
    inclinacao_st: Literal["Up", "Flat", "Down"] = Field(
        description="Inclinação do segmento ST no pico do exercício: Up (ascendente), "
        "Flat (plana) ou Down (descendente)",
        examples=["Flat"],
    )


class AvaliacaoViewSchema(AvaliacaoSchema):
    """Avaliação registrada: dados informados e resultado previsto pelo modelo."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Identificador sequencial da avaliação", examples=[1])
    resultado: Literal[0, 1] = Field(
        description="Classe prevista: 0 (sem indício de doença cardíaca) ou 1 (com indício)",
        examples=[1],
    )
    descricao_resultado: str = Field(
        description="Descrição da classe prevista", examples=["Com indício de doença cardíaca"]
    )
    probabilidade: float | None = Field(
        description="Probabilidade estimada pelo modelo para a classe 1", examples=[0.61]
    )
    data_avaliacao: datetime = Field(description="Data e hora em que a avaliação foi registrada")


class ListagemBuscaSchema(BaseModel):
    """Parâmetros de consulta da listagem do histórico."""

    limite: int = Field(
        default=LIMITE_PADRAO_HISTORICO,
        ge=1,
        le=LIMITE_MAXIMO_HISTORICO,
        description="Quantidade máxima de avaliações devolvidas",
    )


class ListagemAvaliacoesSchema(BaseModel):
    """Lista de avaliações registradas, da mais recente para a mais antiga."""

    avaliacoes: list[AvaliacaoViewSchema]


class AvaliacaoBuscaSchema(BaseModel):
    """Identificação de uma avaliação pelo seu número."""

    id: int = Field(ge=1, description="Identificador da avaliação")


class AvaliacaoRemovidaSchema(BaseModel):
    """Confirmação da remoção de uma avaliação."""

    mensagem: str = Field(examples=["Avaliação removida."])
    id: int = Field(examples=[1])


def apresentar_avaliacao(avaliacao: Avaliacao) -> dict:
    """Converte uma avaliação do banco de dados para o formato de resposta da API."""
    return AvaliacaoViewSchema.model_validate(avaliacao).model_dump(mode="json")


def apresentar_avaliacoes(avaliacoes: list[Avaliacao]) -> dict:
    """Converte uma lista de avaliações para o formato de resposta da API."""
    return {"avaliacoes": [apresentar_avaliacao(avaliacao) for avaliacao in avaliacoes]}
