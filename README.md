# MVP — Classificação de Doença Cardíaca com Machine Learning

MVP da sprint **Qualidade de Software, Segurança e Sistemas Inteligentes** da Pós-Graduação em Engenharia de Software da PUC-Rio.

**Aluno:** Daniel Kautscher

O projeto treina um modelo de machine learning clássico que indica, a partir de 11 dados clínicos, se um paciente tem indício de doença cardíaca, e embarca esse modelo em uma aplicação full stack. O repositório reúne o notebook de criação do modelo, o back-end, o front-end e os testes automatizados.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DanielKautscher/mvp-doenca-cardiaca/blob/main/notebook/MVP_Classificacao_Doenca_Cardiaca.ipynb)

## Vídeo de apresentação

[Assista ao vídeo de apresentação (até 3 minutos)](https://youtu.be/90_uODziAmo)

## 1. Visão geral

O notebook treina e compara quatro algoritmos (KNN, Árvore de Classificação, Naive Bayes e SVM) e exporta o melhor modelo. O back-end carrega esse arquivo uma única vez, na inicialização, e o usa para classificar os dados enviados pelo front-end. O PyTest avalia o mesmo arquivo com o conjunto de teste exportado pelo notebook.

```mermaid
flowchart LR
    N[Notebook no Colab] -- exporta --> M[(Modelo .pkl e hash)]
    N -- exporta --> T[(Conjunto de teste)]
    F[Front-end HTML, CSS e JavaScript] -- JSON --> A[API Flask]
    A -- carrega e consulta --> M
    A -- registra --> B[(SQLite)]
    P[PyTest] -- avalia --> M
    P -- usa --> T
```

| Item do enunciado | Onde está |
| --- | --- |
| Dataset de classificação carregado por URL | `api/MachineLearning/data/heart.csv`, lido no notebook pela URL raw deste repositório |
| Notebook com holdout, normalização e padronização, quatro algoritmos, cross-validation, pipelines, otimização de hiperparâmetros, avaliação e exportação | `notebook/MVP_Classificacao_Doenca_Cardiaca.ipynb` |
| Aplicação full stack com o modelo embarcado | `api/` (back-end) e `front/` (front-end) |
| Teste automatizado de desempenho do modelo | `api/tests/test_modelo.py` |
| Reflexão sobre desenvolvimento de software seguro | seção 12 do notebook e seção 6 deste README |

## 2. Estrutura do repositório

```
mvp-doenca-cardiaca/
├── notebook/
│   └── MVP_Classificacao_Doenca_Cardiaca.ipynb   # criação do modelo (relatório)
├── api/                                           # back-end (Flask)
│   ├── app.py                                     # rotas da API e carga do modelo
│   ├── config.py                                  # caminhos e parâmetros
│   ├── logger.py                                  # registro de eventos
│   ├── requirements.txt
│   ├── model/                                     # banco de dados e classes do modelo de ML
│   ├── schemas/                                   # validação das entradas e formato das saídas
│   ├── tests/                                     # PyTest: desempenho do modelo e rotas da API
│   └── MachineLearning/
│       ├── data/                                  # dataset e conjunto de teste (holdout)
│       └── pipelines/                             # modelo exportado (.pkl) e seu hash (.sha256)
├── front/                                         # front-end (HTML, CSS e JavaScript puros)
│   ├── index.html
│   ├── styles.css
│   ├── scripts.js
│   ├── ecg.js
│   └── fonts/
└── .github/workflows/testes.yml                   # executa o PyTest a cada push
```

## 3. Notebook de machine learning

O notebook é o relatório da criação do modelo e pode ser aberto pelo selo "Open in Colab" acima. Ele roda do início ao fim sem configuração, porque lê o dataset pela URL raw deste repositório.

**Dataset.** [Heart Failure Prediction Dataset](https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction) (fedesoriano, Kaggle, 2021), com 918 pacientes, 11 atributos clínicos e a classe `HeartDisease` (1 = com doença cardíaca, 0 = sem doença).

**Resultados.** A tabela resume os quatro algoritmos depois da otimização de hiperparâmetros. A acurácia de validação cruzada foi medida no conjunto de treino (734 registros, 10 partições) e as demais métricas no conjunto de teste (184 registros).

| Algoritmo | Melhor configuração | Acurácia (validação cruzada) | Acurácia (teste) | Precisão | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- |
| **KNN (modelo final)** | dados padronizados, 15 vizinhos, distância de Manhattan | 0,868 | 0,875 | 0,883 | 0,892 | 0,888 |
| SVM | dados padronizados, kernel RBF, C = 1 | 0,865 | 0,870 | 0,855 | 0,922 | 0,887 |
| Naive Bayes | dados normalizados, var_smoothing = 0,1 | 0,861 | 0,842 | 0,901 | 0,804 | 0,850 |
| Árvore de Classificação | dados padronizados, profundidade máxima 3 | 0,846 | 0,815 | 0,847 | 0,814 | 0,830 |

O modelo final foi escolhido pela maior acurácia na validação cruzada, antes da consulta ao conjunto de teste. O arquivo exportado contém o pipeline completo (imputação, codificação, padronização e classificador), de modo que o back-end entrega os dados brutos e recebe a predição.

## 4. Como executar a aplicação

### 4.1 Pré-requisitos

- Python 3.11, 3.12, 3.13 ou 3.14
- Um navegador atual

### 4.2 Back-end

Na pasta `api`, crie o ambiente virtual, instale as dependências e inicie a API:

```bash
cd api
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux ou macOS
pip install -r requirements.txt
flask run --host 127.0.0.1 --port 5000
```

A documentação interativa (Swagger) fica em <http://127.0.0.1:5000/>. O banco de dados SQLite é criado automaticamente em `api/database/` na primeira execução.

No macOS, a porta 5000 pode estar ocupada pelo AirPlay. Nesse caso, inicie a API em outra porta (por exemplo, `--port 5001`) e altere a constante `URL_API` no início de `front/scripts.js`.

### 4.3 Front-end

Com a API em execução, abra o arquivo `front/index.html` no navegador. Preencha a ficha (ou use um dos exemplos prontos) e clique em **Avaliar paciente**: o resultado aparece no painel ao lado e a avaliação entra no histórico.

### 4.4 Rotas da API

| Método | Rota | Função |
| --- | --- | --- |
| `POST` | `/avaliacoes` | Classifica o paciente com o modelo embarcado e registra a avaliação |
| `GET` | `/avaliacoes` | Lista as avaliações mais recentes (parâmetro opcional `limite`) |
| `DELETE` | `/avaliacoes/{id}` | Remove uma avaliação do histórico |
| `GET` | `/` | Redireciona para a documentação Swagger |

Exemplo de requisição para `POST /avaliacoes`:

```json
{
  "idade": 54,
  "sexo": "M",
  "tipo_dor_toracica": "NAP",
  "pressao_repouso": 135,
  "colesterol": 240,
  "glicemia_jejum_alta": false,
  "ecg_repouso": "Normal",
  "freq_cardiaca_max": 140,
  "angina_exercicio": false,
  "depressao_st": 1.0,
  "inclinacao_st": "Flat"
}
```

A resposta repete os dados enviados e acrescenta `id`, `resultado` (0 ou 1), `descricao_resultado`, `probabilidade` e `data_avaliacao`.

## 5. Teste automatizado do modelo (PyTest)

Com o ambiente virtual ativo, na pasta `api`:

```bash
pytest -v
```

O arquivo `tests/test_modelo.py` carrega o mesmo arquivo de modelo usado pela API e o avalia com o conjunto de teste (holdout) exportado pelo notebook, que o modelo não viu no treinamento. O teste falha se qualquer métrica ficar abaixo do mínimo exigido.

| Métrica | Mínimo exigido | Modelo atual |
| --- | --- | --- |
| Acurácia | 0,80 | 0,875 |
| Precisão | 0,80 | 0,883 |
| Recall | 0,85 | 0,892 |
| F1 | 0,82 | 0,888 |

O recall (proporção de pacientes com doença que o modelo identifica) tem o limite mais alto porque o erro mais grave neste problema é o falso negativo, isto é, deixar de sinalizar um paciente doente. Além dos requisitos de desempenho, os testes conferem a integridade do arquivo do modelo, as classes devolvidas, dois perfis clínicos opostos e a recusa de um modelo ingênuo, que sempre prevê a classe mais frequente. O arquivo `tests/test_api.py` cobre as rotas, a validação das entradas e a correspondência entre a predição da API e a do modelo.

**Substituição do modelo.** Para trocar o modelo por uma nova versão:

1. Execute o notebook e copie `modelo_doenca_cardiaca.pkl` e `modelo_doenca_cardiaca.sha256` para `api/MachineLearning/pipelines/`, e os dois arquivos do conjunto de teste para `api/MachineLearning/data/`.
2. Rode `pytest -v`.
3. Só publique o novo modelo se todos os testes passarem.

O fluxo `.github/workflows/testes.yml` repete essa verificação automaticamente a cada push, de modo que um modelo abaixo dos requisitos fica sinalizado antes da implantação.

**Versão do scikit-learn.** Um modelo salvo pelo scikit-learn só abre com garantia na versão em que foi gerado. Por isso, o notebook instala a mesma versão fixada em `api/requirements.txt` (1.7.2) antes de treinar. Se essa versão for alterada, ela deve mudar nos dois lugares.

## 6. Segurança e privacidade

A aplicação lida com dados de saúde, que a LGPD classifica como dados pessoais sensíveis. A reflexão completa, com uma demonstração de anonimização (k-anonimato e generalização da idade), está na seção 12 do notebook. Em resumo:

**Práticas adotadas neste MVP**

- **Minimização de dados:** a ficha não pede nome, documento nem contato, e o histórico guarda apenas os dados clínicos, o resultado e a data.
- **Validação no servidor:** tipos, faixas de valores e categorias são conferidos com Pydantic, e campos desconhecidos são recusados.
- **Consultas parametrizadas:** o acesso ao banco é feito com o ORM do SQLAlchemy, o que evita injeção de SQL.
- **Saída tratada no front-end:** o conteúdo vindo da API é inserido na página como texto, e não como HTML, o que evita a injeção de scripts (XSS). A página não carrega recursos de terceiros.
- **Erros e logs sem dados sensíveis:** as respostas de erro não expõem detalhes internos e os registros de log não incluem dados clínicos.
- **Integridade do modelo:** arquivos `pickle` e `joblib` podem executar código ao serem abertos. A API só carrega o modelo se o hash SHA-256 do arquivo coincidir com o hash registrado.
- **Eliminação de registros:** a rota de exclusão permite remover uma avaliação do histórico.
- **Dependências com versões fixadas** e testes automatizados a cada push.

**Práticas necessárias em produção**

- Autenticação e autorização por perfil de usuário.
- HTTPS e banco de dados cifrado.
- Restrição das origens aceitas pelo CORS (variável de ambiente `ORIGENS_PERMITIDAS`) e limite de requisições.
- Pseudonimização do identificador do paciente, generalização da idade e prazo de retenção definido para os dados.
- Trilha de auditoria de acessos e análise automatizada de vulnerabilidades.
- Proteção do arquivo do modelo: o KNN guarda os registros de treino, então um modelo treinado com dados reais precisa da mesma proteção dada a esses dados.

## 7. Limitações

- **Desempenho menor para mulheres.** Na validação cruzada, o recall foi de 0,83 para mulheres e de 0,91 para homens. As mulheres são 21% do dataset.
- **Dados antigos e de outros países.** As bases de origem foram coletadas em hospitais dos Estados Unidos, da Hungria e da Suíça e disponibilizadas no fim da década de 1980. O modelo não foi validado com pacientes brasileiros.
- **Conjunto de teste pequeno.** Com 184 registros, a acurácia tem margem de incerteza de cerca de 5 pontos percentuais.
- **Probabilidade sem calibração.** O valor exibido reflete a concordância entre os vizinhos mais próximos e não é um risco clínico calibrado.

Esta é uma ferramenta acadêmica de apoio à triagem. Ela não substitui exames nem a avaliação de um profissional de saúde.

## 8. Créditos

- **Dataset:** fedesoriano. *Heart Failure Prediction Dataset*. Kaggle, setembro de 2021. Disponível em <https://www.kaggle.com/datasets/fedesoriano/heart-failure-prediction>. Licença da base: Open Database License (ODbL), com o conteúdo pertencendo aos autores originais das cinco bases do repositório UCI que ele combina.
- **Fontes do front-end:** Barlow e Barlow Semi Condensed, de Jeremy Tribby, sob a SIL Open Font License (`front/fonts/OFL.txt`).
