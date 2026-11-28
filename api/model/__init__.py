"""Camada de modelo: persistência com SQLAlchemy e classes do modelo de machine learning."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import config
from model.avaliacao import Avaliacao
from model.avaliador import Avaliador
from model.base import Base
from model.carregador import Carregador
from model.modelo import Modelo, ModeloInvalidoError
from model.preprocessador import PreProcessador

__all__ = [
    "Avaliacao",
    "Avaliador",
    "Carregador",
    "Modelo",
    "ModeloInvalidoError",
    "PreProcessador",
    "Session",
    "engine",
]

# Cria a pasta do banco de dados local, a conexão e as tabelas (caso ainda não existam)
config.PASTA_BANCO.mkdir(exist_ok=True)
engine = create_engine(config.URL_BANCO)
Session = sessionmaker(bind=engine, expire_on_commit=False)
Base.metadata.create_all(engine)
