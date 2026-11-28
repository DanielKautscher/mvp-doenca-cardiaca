"""Classe base das tabelas do banco de dados."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Classe da qual herdam todas as tabelas mapeadas pelo SQLAlchemy."""
