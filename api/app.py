"""API de apoio à triagem de doença cardíaca com modelo de machine learning embarcado."""

from flask import jsonify, redirect
from flask_cors import CORS
from flask_openapi3 import Info, OpenAPI, Tag
from pydantic import ValidationError
from sqlalchemy import select
from werkzeug.exceptions import HTTPException

import config
from logger import logger
from model import Avaliacao, Modelo, PreProcessador, Session
from schemas import (
    MENSAGEM_ERRO_INTERNO,
    MENSAGEM_ERRO_VALIDACAO,
    AvaliacaoBuscaSchema,
    AvaliacaoRemovidaSchema,
    AvaliacaoSchema,
    AvaliacaoViewSchema,
    ErroSchema,
    ErroValidacaoSchema,
    ListagemAvaliacoesSchema,
    ListagemBuscaSchema,
    apresentar_avaliacao,
    apresentar_avaliacoes,
    descrever_erro_http,
    descrever_erros_de_validacao,
)


def responder_erro_de_validacao(erro: ValidationError):
    """Monta a resposta 422 devolvida quando os dados da requisição são inválidos."""
    resposta = jsonify(
        mensagem=MENSAGEM_ERRO_VALIDACAO, detalhes=descrever_erros_de_validacao(erro)
    )
    resposta.status_code = 422
    return resposta


info = Info(
    title="API de Predição de Doença Cardíaca",
    version="1.0.0",
    description="Recebe dados clínicos de um paciente, classifica-os com um modelo de machine "
    "learning embarcado e mantém um histórico das avaliações. Ferramenta acadêmica de apoio à "
    "triagem, que não substitui a avaliação de um profissional de saúde.",
)
app = OpenAPI(__name__, info=info, validation_error_callback=responder_erro_de_validacao)
app.json.ensure_ascii = False  # mantém os acentos legíveis nas respostas em JSON
CORS(app, origins=config.ORIGENS_PERMITIDAS)

avaliacao_tag = Tag(
    name="Avaliação",
    description="Predição de doença cardíaca e histórico das avaliações registradas",
)

# O modelo é carregado uma única vez, na inicialização, e reutilizado em todas as requisições.
# Se o arquivo estiver ausente ou adulterado, a API não inicia.
modelo = Modelo.carregar(config.CAMINHO_MODELO, config.CAMINHO_HASH_MODELO)
logger.info("Modelo carregado de %s", config.CAMINHO_MODELO.name)


@app.errorhandler(Exception)
def tratar_erro(erro: Exception):
    """Devolve erros em JSON, sem expor detalhes internos da aplicação."""
    if isinstance(erro, HTTPException):
        if erro.response is not None:
            return erro.response
        return {"mensagem": descrever_erro_http(erro.code)}, erro.code
    logger.exception("Erro inesperado ao processar a requisição")
    return {"mensagem": MENSAGEM_ERRO_INTERNO}, 500


@app.get("/", doc_ui=False)
def abrir_documentacao():
    """Redireciona para a documentação interativa da API (Swagger)."""
    return redirect("/openapi/swagger")


@app.post(
    "/avaliacoes",
    tags=[avaliacao_tag],
    responses={201: AvaliacaoViewSchema, 422: ErroValidacaoSchema},
)
def avaliar_paciente(body: AvaliacaoSchema):
    """Classifica um paciente com o modelo embarcado e registra a avaliação no histórico.

    Devolve a classe prevista (0 = sem indício de doença cardíaca, 1 = com indício)
    e a probabilidade estimada pelo modelo para a classe 1.
    """
    dados = body.model_dump()
    entrada = PreProcessador.preparar_entrada(dados)
    resultado = int(modelo.prever(entrada)[0])
    probabilidades = modelo.prever_probabilidade(entrada)
    probabilidade = None if probabilidades is None else round(float(probabilidades[0]), 4)

    avaliacao = Avaliacao(**dados, resultado=resultado, probabilidade=probabilidade)
    with Session() as sessao:
        sessao.add(avaliacao)
        sessao.commit()

    logger.info("Avaliação %d registrada", avaliacao.id)
    return apresentar_avaliacao(avaliacao), 201


@app.get(
    "/avaliacoes",
    tags=[avaliacao_tag],
    responses={200: ListagemAvaliacoesSchema, 422: ErroValidacaoSchema},
)
def listar_avaliacoes(query: ListagemBuscaSchema):
    """Lista as avaliações mais recentes do histórico, da mais nova para a mais antiga."""
    consulta = select(Avaliacao).order_by(Avaliacao.id.desc()).limit(query.limite)
    with Session() as sessao:
        avaliacoes = sessao.scalars(consulta).all()
    return apresentar_avaliacoes(avaliacoes), 200


@app.delete(
    "/avaliacoes/<int:id>",
    tags=[avaliacao_tag],
    responses={200: AvaliacaoRemovidaSchema, 404: ErroSchema, 422: ErroValidacaoSchema},
)
def remover_avaliacao(path: AvaliacaoBuscaSchema):
    """Remove do histórico a avaliação com o identificador informado."""
    with Session() as sessao:
        avaliacao = sessao.get(Avaliacao, path.id)
        if avaliacao is None:
            return {"mensagem": "Avaliação não encontrada."}, 404
        sessao.delete(avaliacao)
        sessao.commit()

    logger.info("Avaliação %d removida", path.id)
    return {"mensagem": "Avaliação removida.", "id": path.id}, 200
