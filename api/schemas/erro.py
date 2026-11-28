"""Esquemas e mensagens das respostas de erro."""

from pydantic import BaseModel, Field, ValidationError

MENSAGEM_ERRO_VALIDACAO = "Dados de entrada inválidos."
MENSAGEM_ERRO_INTERNO = "Erro interno ao processar a requisição."
MENSAGEM_ERRO_HTTP_PADRAO = "A requisição não pôde ser atendida."
MENSAGENS_ERRO_HTTP = {
    404: "Recurso não encontrado.",
    405: "Método não permitido para este recurso.",
}

# Mensagens em português para os tipos de erro de validação mais comuns do Pydantic
MENSAGENS_VALIDACAO = {
    "missing": "campo obrigatório não informado",
    "extra_forbidden": "campo não permitido",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "less_than_equal": "deve ser menor ou igual a {le}",
    "literal_error": "deve ser um dos valores permitidos: {expected}",
    "int_parsing": "deve ser um número inteiro",
    "int_from_float": "deve ser um número inteiro",
    "int_type": "deve ser um número inteiro",
    "float_parsing": "deve ser um número",
    "float_type": "deve ser um número",
    "bool_parsing": "deve ser verdadeiro ou falso",
    "bool_type": "deve ser verdadeiro ou falso",
}
MENSAGEM_VALIDACAO_PADRAO = "valor inválido"


class ErroSchema(BaseModel):
    """Resposta de erro com uma mensagem descritiva."""

    mensagem: str = Field(examples=["Avaliação não encontrada."])


class ErroValidacaoSchema(BaseModel):
    """Resposta devolvida quando os dados enviados não passam na validação."""

    mensagem: str = Field(examples=[MENSAGEM_ERRO_VALIDACAO])
    detalhes: list[str] = Field(examples=[["idade: deve ser maior ou igual a 18"]])


def descrever_erro_http(codigo: int | None) -> str:
    """Devolve a mensagem em português correspondente a um código de erro HTTP."""
    return MENSAGENS_ERRO_HTTP.get(codigo, MENSAGEM_ERRO_HTTP_PADRAO)


def descrever_erros_de_validacao(erro: ValidationError) -> list[str]:
    """Traduz os erros do Pydantic para frases curtas, sem expor detalhes internos da aplicação."""
    descricoes = []
    for item in erro.errors():
        campo = ".".join(str(parte) for parte in item["loc"]) or "corpo da requisição"
        modelo_da_mensagem = MENSAGENS_VALIDACAO.get(item["type"], MENSAGEM_VALIDACAO_PADRAO)
        mensagem = modelo_da_mensagem.format(**item.get("ctx", {})).replace(" or ", " ou ")
        descricoes.append(f"{campo}: {mensagem}")
    return descricoes
