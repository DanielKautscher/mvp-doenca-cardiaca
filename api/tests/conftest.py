"""Configuração compartilhada pelos testes da API."""

import os
import shutil
import tempfile
from pathlib import Path

import pytest

# Os testes usam um banco de dados em pasta temporária, para não alterar o banco da aplicação.
# A variável de ambiente precisa ser definida antes da primeira importação dos módulos da API.
PASTA_TEMPORARIA = Path(tempfile.mkdtemp(prefix="mvp_doenca_cardiaca_"))
os.environ["URL_BANCO"] = f"sqlite:///{(PASTA_TEMPORARIA / 'testes.sqlite3').as_posix()}"

import config  # noqa: E402
from model import Carregador, Modelo, engine  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def remover_banco_temporario():
    """Apaga o banco de dados temporário ao final da sessão de testes."""
    yield
    engine.dispose()
    shutil.rmtree(PASTA_TEMPORARIA, ignore_errors=True)


@pytest.fixture(scope="session")
def modelo() -> Modelo:
    """Modelo embarcado na API, carregado do mesmo arquivo usado pela aplicação."""
    return Modelo.carregar(config.CAMINHO_MODELO, config.CAMINHO_HASH_MODELO)


@pytest.fixture(scope="session")
def conjunto_de_teste():
    """Atributos e classes reais do conjunto de teste (holdout) exportado pelo notebook."""
    return Carregador.carregar_conjunto_de_teste(config.CAMINHO_X_TESTE, config.CAMINHO_Y_TESTE)
