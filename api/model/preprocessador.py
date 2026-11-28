"""Conversão dos dados recebidos pela API para o formato de entrada do modelo."""

import pandas as pd


class PreProcessador:
    """Traduz os campos da API para as colunas com que o modelo foi treinado.

    As transformações numéricas (imputação, codificação e padronização) não são feitas aqui:
    elas fazem parte do pipeline exportado pelo notebook e são aplicadas pelo próprio modelo.
    """

    MAPA_ATRIBUTOS = {
        "idade": "Age",
        "sexo": "Sex",
        "tipo_dor_toracica": "ChestPainType",
        "pressao_repouso": "RestingBP",
        "colesterol": "Cholesterol",
        "glicemia_jejum_alta": "FastingBS",
        "ecg_repouso": "RestingECG",
        "freq_cardiaca_max": "MaxHR",
        "angina_exercicio": "ExerciseAngina",
        "depressao_st": "Oldpeak",
        "inclinacao_st": "ST_Slope",
    }

    @classmethod
    def preparar_entrada(cls, dados: dict) -> pd.DataFrame:
        """Monta um DataFrame de uma linha com as colunas e as codificações do dataset de treino."""
        registro = {coluna: dados[campo] for campo, coluna in cls.MAPA_ATRIBUTOS.items()}
        registro["FastingBS"] = int(registro["FastingBS"])
        registro["ExerciseAngina"] = "Y" if registro["ExerciseAngina"] else "N"
        return pd.DataFrame([registro])
