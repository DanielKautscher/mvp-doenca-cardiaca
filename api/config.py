"""Configurações da API: caminhos dos artefatos e parâmetros lidos do ambiente."""

import os
from pathlib import Path

PASTA_API = Path(__file__).resolve().parent
PASTA_MACHINE_LEARNING = PASTA_API / "MachineLearning"

# Artefatos gerados pelo notebook de machine learning
CAMINHO_MODELO = PASTA_MACHINE_LEARNING / "pipelines" / "modelo_doenca_cardiaca.pkl"
CAMINHO_HASH_MODELO = PASTA_MACHINE_LEARNING / "pipelines" / "modelo_doenca_cardiaca.sha256"
CAMINHO_X_TESTE = PASTA_MACHINE_LEARNING / "data" / "X_test_doenca_cardiaca.csv"
CAMINHO_Y_TESTE = PASTA_MACHINE_LEARNING / "data" / "y_test_doenca_cardiaca.csv"

# Banco de dados: SQLite local por padrão; a variável de ambiente URL_BANCO permite trocar a URL
PASTA_BANCO = PASTA_API / "database"
URL_BANCO = os.getenv("URL_BANCO", f"sqlite:///{(PASTA_BANCO / 'db.sqlite3').as_posix()}")

# Origens autorizadas a chamar a API (CORS). Em produção, informar apenas o endereço do front-end.
ORIGENS_PERMITIDAS = os.getenv("ORIGENS_PERMITIDAS", "*").split(",")
