"""Testes de desempenho do modelo de machine learning embarcado na API.

Estes testes são o critério de aceite do modelo. Eles avaliam o arquivo que está em
MachineLearning/pipelines com o conjunto de teste (holdout) exportado pelo notebook, que o
modelo não viu durante o treinamento. Sempre que o arquivo do modelo for substituído, os testes
devem ser executados: se algum requisito não for atingido, o novo modelo não deve ser implantado.

Para executar, na pasta api: pytest -v
"""

import pytest
from sklearn.dummy import DummyClassifier

import config
from model import Avaliador, Modelo, ModeloInvalidoError, PreProcessador

# Requisitos mínimos de desempenho no conjunto de teste, definidos na seção 1.3 do notebook.
# O recall tem o limite mais alto porque o erro mais grave neste problema é o falso negativo,
# isto é, deixar de sinalizar um paciente que tem doença cardíaca.
REQUISITOS_DESEMPENHO = {
    "acuracia": 0.80,
    "precisao": 0.80,
    "recall": 0.85,
    "f1": 0.82,
}
CLASSES_VALIDAS = {0, 1}
TAMANHO_MINIMO_DO_CONJUNTO_DE_TESTE = 150

PERFIL_DE_ALTO_RISCO = {
    "idade": 62,
    "sexo": "M",
    "tipo_dor_toracica": "ASY",
    "pressao_repouso": 150,
    "colesterol": 270,
    "glicemia_jejum_alta": True,
    "ecg_repouso": "ST",
    "freq_cardiaca_max": 108,
    "angina_exercicio": True,
    "depressao_st": 2.5,
    "inclinacao_st": "Flat",
}
PERFIL_DE_BAIXO_RISCO = {
    "idade": 38,
    "sexo": "F",
    "tipo_dor_toracica": "ATA",
    "pressao_repouso": 118,
    "colesterol": 195,
    "glicemia_jejum_alta": False,
    "ecg_repouso": "Normal",
    "freq_cardiaca_max": 172,
    "angina_exercicio": False,
    "depressao_st": 0.0,
    "inclinacao_st": "Up",
}


@pytest.fixture(scope="module")
def metricas(modelo, conjunto_de_teste) -> dict[str, float]:
    """Métricas do modelo embarcado no conjunto de teste."""
    X, y = conjunto_de_teste
    return Avaliador.avaliar(modelo, X, y)


def test_arquivo_do_modelo_esta_integro():
    """O hash SHA-256 do arquivo do modelo deve ser igual ao hash registrado."""
    Modelo.verificar_integridade(config.CAMINHO_MODELO, config.CAMINHO_HASH_MODELO)


def test_arquivo_adulterado_nao_e_carregado(tmp_path):
    """Um arquivo de modelo com conteúdo alterado deve ser recusado antes de ser aberto."""
    arquivo_adulterado = tmp_path / "modelo_adulterado.pkl"
    arquivo_adulterado.write_bytes(config.CAMINHO_MODELO.read_bytes() + b"alteracao")

    with pytest.raises(ModeloInvalidoError):
        Modelo.carregar(arquivo_adulterado, config.CAMINHO_HASH_MODELO)


def test_conjunto_de_teste_e_adequado_para_a_avaliacao(conjunto_de_teste):
    """O conjunto de teste deve ter tamanho suficiente e exemplos das duas classes."""
    X, y = conjunto_de_teste

    assert len(X) == len(y)
    assert len(y) >= TAMANHO_MINIMO_DO_CONJUNTO_DE_TESTE
    assert set(y.unique()) == CLASSES_VALIDAS


@pytest.mark.parametrize("metrica", REQUISITOS_DESEMPENHO)
def test_modelo_atende_ao_requisito_de_desempenho(metricas, metrica):
    """Cada métrica do modelo deve atingir o mínimo exigido."""
    obtido, minimo = metricas[metrica], REQUISITOS_DESEMPENHO[metrica]

    assert obtido >= minimo, f"{metrica} = {obtido:.4f}, abaixo do mínimo exigido de {minimo:.2f}"


def test_predicoes_pertencem_as_classes_validas(modelo, conjunto_de_teste):
    """O modelo só pode devolver as classes 0 (sem doença) e 1 (com doença)."""
    X, _ = conjunto_de_teste

    assert set(modelo.prever(X)) <= CLASSES_VALIDAS


def test_probabilidades_ficam_entre_zero_e_um(modelo, conjunto_de_teste):
    """Quando o modelo fornece probabilidades, elas devem estar no intervalo de 0 a 1."""
    X, _ = conjunto_de_teste
    probabilidades = modelo.prever_probabilidade(X)

    assert probabilidades is None or ((probabilidades >= 0) & (probabilidades <= 1)).all()


@pytest.mark.parametrize(
    "perfil, classe_esperada",
    [(PERFIL_DE_ALTO_RISCO, 1), (PERFIL_DE_BAIXO_RISCO, 0)],
    ids=["perfil_de_alto_risco", "perfil_de_baixo_risco"],
)
def test_modelo_classifica_corretamente_perfis_extremos(modelo, perfil, classe_esperada):
    """Perfis clínicos claramente opostos devem receber classes opostas."""
    entrada = PreProcessador.preparar_entrada(perfil)

    assert int(modelo.prever(entrada)[0]) == classe_esperada


def test_modelo_inadequado_e_reprovado_pelos_requisitos(conjunto_de_teste):
    """Os requisitos devem barrar um modelo que sempre prevê a classe mais frequente.

    Esse modelo ingênuo alcança recall de 100%, mas não distingue os pacientes. O teste confirma
    que o conjunto de requisitos impede a implantação de um modelo desse tipo.
    """
    X, y = conjunto_de_teste
    modelo_ingenuo = Modelo(DummyClassifier(strategy="most_frequent").fit(X, y))

    metricas_do_modelo_ingenuo = Avaliador.avaliar(modelo_ingenuo, X, y)
    requisitos_nao_atendidos = Avaliador.listar_requisitos_nao_atendidos(
        metricas_do_modelo_ingenuo, REQUISITOS_DESEMPENHO
    )

    assert {"acuracia", "precisao"} <= set(requisitos_nao_atendidos)
