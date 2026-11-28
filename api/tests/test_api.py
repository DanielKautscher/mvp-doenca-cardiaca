"""Testes das rotas da API: predição, validação de entrada e histórico de avaliações."""

import pytest
from sqlalchemy import delete

from app import app
from model import Avaliacao, PreProcessador, Session

PACIENTE_VALIDO = {
    "idade": 54,
    "sexo": "M",
    "tipo_dor_toracica": "NAP",
    "pressao_repouso": 135,
    "colesterol": 240,
    "glicemia_jejum_alta": False,
    "ecg_repouso": "Normal",
    "freq_cardiaca_max": 140,
    "angina_exercicio": False,
    "depressao_st": 1.0,
    "inclinacao_st": "Flat",
}
QUANTIDADE_DE_REGISTROS_COMPARADOS = 25


@pytest.fixture()
def cliente():
    """Cliente de teste da API, com o histórico vazio no início de cada teste."""
    with Session() as sessao:
        sessao.execute(delete(Avaliacao))
        sessao.commit()
    with app.test_client() as cliente_de_teste:
        yield cliente_de_teste


def converter_registro_em_requisicao(registro: dict) -> dict:
    """Converte um registro do dataset (colunas originais) para o formato de entrada da API."""
    requisicao = {
        campo: registro[coluna] for campo, coluna in PreProcessador.MAPA_ATRIBUTOS.items()
    }
    requisicao["glicemia_jejum_alta"] = bool(requisicao["glicemia_jejum_alta"])
    requisicao["angina_exercicio"] = requisicao["angina_exercicio"] == "Y"
    return requisicao


def test_avaliacao_valida_devolve_a_predicao(cliente):
    resposta = cliente.post("/avaliacoes", json=PACIENTE_VALIDO)
    avaliacao = resposta.get_json()

    assert resposta.status_code == 201
    assert avaliacao["resultado"] in (0, 1)
    assert avaliacao["descricao_resultado"]
    assert 0 <= avaliacao["probabilidade"] <= 1
    assert {campo: avaliacao[campo] for campo in PACIENTE_VALIDO} == PACIENTE_VALIDO


@pytest.mark.parametrize(
    "alteracao",
    [
        {"idade": 7},
        {"colesterol": 5000},
        {"sexo": "X"},
        {"inclinacao_st": "Diagonal"},
        {"pressao_repouso": "alta"},
        {"campo_desconhecido": 1},
    ],
    ids=[
        "idade_abaixo_do_minimo",
        "colesterol_acima_do_maximo",
        "sexo_inexistente",
        "inclinacao_inexistente",
        "pressao_nao_numerica",
        "campo_nao_permitido",
    ],
)
def test_dados_invalidos_sao_recusados(cliente, alteracao):
    resposta = cliente.post("/avaliacoes", json={**PACIENTE_VALIDO, **alteracao})

    assert resposta.status_code == 422
    assert resposta.get_json()["detalhes"]
    assert cliente.get("/avaliacoes").get_json()["avaliacoes"] == []


def test_campo_obrigatorio_ausente_e_recusado(cliente):
    paciente_incompleto = {
        campo: valor for campo, valor in PACIENTE_VALIDO.items() if campo != "idade"
    }

    resposta = cliente.post("/avaliacoes", json=paciente_incompleto)

    assert resposta.status_code == 422


def test_historico_lista_da_avaliacao_mais_recente_para_a_mais_antiga(cliente):
    primeira = cliente.post("/avaliacoes", json=PACIENTE_VALIDO).get_json()
    segunda = cliente.post("/avaliacoes", json={**PACIENTE_VALIDO, "idade": 60}).get_json()

    resposta = cliente.get("/avaliacoes")

    assert resposta.status_code == 200
    assert [avaliacao["id"] for avaliacao in resposta.get_json()["avaliacoes"]] == [
        segunda["id"],
        primeira["id"],
    ]


def test_listagem_respeita_o_limite_informado(cliente):
    for _ in range(3):
        cliente.post("/avaliacoes", json=PACIENTE_VALIDO)

    resposta = cliente.get("/avaliacoes?limite=2")

    assert len(resposta.get_json()["avaliacoes"]) == 2


def test_avaliacao_removida_sai_do_historico(cliente):
    avaliacao = cliente.post("/avaliacoes", json=PACIENTE_VALIDO).get_json()

    resposta = cliente.delete(f"/avaliacoes/{avaliacao['id']}")

    assert resposta.status_code == 200
    assert cliente.get("/avaliacoes").get_json()["avaliacoes"] == []


def test_remocao_de_avaliacao_inexistente_devolve_404(cliente):
    resposta = cliente.delete("/avaliacoes/999999")

    assert resposta.status_code == 404
    assert resposta.get_json()["mensagem"]


def test_predicao_da_api_e_igual_a_do_modelo(cliente, modelo, conjunto_de_teste):
    """A conversão dos campos da API não pode alterar os valores entregues ao modelo."""
    X, _ = conjunto_de_teste
    registros_validos = X[(X["Cholesterol"] > 0) & (X["RestingBP"] > 0)].head(
        QUANTIDADE_DE_REGISTROS_COMPARADOS
    )
    predicoes_do_modelo = [int(classe) for classe in modelo.prever(registros_validos)]

    predicoes_da_api = []
    for registro in registros_validos.to_dict(orient="records"):
        resposta = cliente.post("/avaliacoes", json=converter_registro_em_requisicao(registro))
        assert resposta.status_code == 201
        predicoes_da_api.append(resposta.get_json()["resultado"])

    assert predicoes_da_api == predicoes_do_modelo
