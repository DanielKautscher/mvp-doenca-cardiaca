"""Configuração do registro de eventos (log) da API.

Os registros informam o que aconteceu (por exemplo, o identificador de uma avaliação),
mas nunca incluem os dados clínicos recebidos nas requisições.
"""

import logging

FORMATO = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def configurar_logger(nome: str = "api") -> logging.Logger:
    """Cria o logger da aplicação com saída no terminal."""
    registrador = logging.getLogger(nome)
    if not registrador.handlers:
        manipulador = logging.StreamHandler()
        manipulador.setFormatter(logging.Formatter(FORMATO))
        registrador.addHandler(manipulador)
        registrador.setLevel(logging.INFO)
    return registrador


logger = configurar_logger()
