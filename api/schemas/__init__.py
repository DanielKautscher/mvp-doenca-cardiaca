"""Esquemas (Pydantic) que definem e validam as entradas e as saídas da API."""

from schemas.avaliacao import (
    AvaliacaoBuscaSchema,
    AvaliacaoRemovidaSchema,
    AvaliacaoSchema,
    AvaliacaoViewSchema,
    ListagemAvaliacoesSchema,
    ListagemBuscaSchema,
    apresentar_avaliacao,
    apresentar_avaliacoes,
)
from schemas.erro import (
    MENSAGEM_ERRO_INTERNO,
    MENSAGEM_ERRO_VALIDACAO,
    ErroSchema,
    ErroValidacaoSchema,
    descrever_erro_http,
    descrever_erros_de_validacao,
)

__all__ = [
    "AvaliacaoBuscaSchema",
    "AvaliacaoRemovidaSchema",
    "AvaliacaoSchema",
    "AvaliacaoViewSchema",
    "ErroSchema",
    "ErroValidacaoSchema",
    "ListagemAvaliacoesSchema",
    "ListagemBuscaSchema",
    "MENSAGEM_ERRO_INTERNO",
    "MENSAGEM_ERRO_VALIDACAO",
    "apresentar_avaliacao",
    "apresentar_avaliacoes",
    "descrever_erro_http",
    "descrever_erros_de_validacao",
]
