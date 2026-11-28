"use strict";

/*
 * Front-end da triagem de doença cardíaca.
 * Envia os dados da ficha para a API, exibe a predição do modelo e mantém o histórico na tela.
 * Todo conteúdo vindo da API é inserido com textContent, nunca como HTML, para evitar injeção de código.
 */

const URL_API = "http://127.0.0.1:5000";
const CAMPOS_NUMERICOS = ["idade", "pressao_repouso", "colesterol", "freq_cardiaca_max", "depressao_st"];
const CAMPOS_SIM_OU_NAO = ["glicemia_jejum_alta", "angina_exercicio"];
const RESULTADO_COM_INDICIO = 1;
const MENSAGEM_API_INDISPONIVEL =
  `Não foi possível conectar à API em ${URL_API}. Verifique se o back-end está em execução e tente de novo.`;

const EXEMPLOS = {
  maiorRisco: {
    idade: 62, sexo: "M", tipo_dor_toracica: "ASY", pressao_repouso: 150, colesterol: 270,
    glicemia_jejum_alta: "sim", ecg_repouso: "ST", freq_cardiaca_max: 108, angina_exercicio: "sim",
    depressao_st: 2.5, inclinacao_st: "Flat",
  },
  menorRisco: {
    idade: 38, sexo: "F", tipo_dor_toracica: "ATA", pressao_repouso: 118, colesterol: 195,
    glicemia_jejum_alta: "nao", ecg_repouso: "Normal", freq_cardiaca_max: 172, angina_exercicio: "nao",
    depressao_st: 0, inclinacao_st: "Up",
  },
};

// Textos exibidos no histórico para os códigos usados pela API
const ROTULOS = {
  sexo: { M: "masculino", F: "feminino" },
  tipo_dor_toracica: {
    ASY: "Assintomático", TA: "Angina típica", ATA: "Angina atípica", NAP: "Dor não anginosa",
  },
  ecg_repouso: {
    Normal: "ECG normal", ST: "ECG com alteração da onda ST-T", LVH: "ECG com hipertrofia ventricular esquerda",
  },
  inclinacao_st: { Up: "ascendente", Flat: "plano", Down: "descendente" },
};

const formatoData = new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" });
const formatoPercentual = new Intl.NumberFormat("pt-BR", { style: "percent" });
const formatoDecimal = new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

const formulario = document.getElementById("formulario-avaliacao");
const botaoAvaliar = document.getElementById("botao-avaliar");
const areaResultado = document.getElementById("resultado-conteudo");
const linhasHistorico = document.getElementById("historico-linhas");
const historicoVazio = document.getElementById("historico-vazio");
const avisoHistorico = document.getElementById("historico-aviso");

/* ---------- Comunicação com a API ---------- */

async function chamarApi(caminho, opcoes = {}) {
  let resposta;
  try {
    resposta = await fetch(`${URL_API}${caminho}`, opcoes);
  } catch {
    throw new Error(MENSAGEM_API_INDISPONIVEL);
  }
  const corpo = await resposta.json().catch(() => ({}));
  if (!resposta.ok) {
    const detalhes = Array.isArray(corpo.detalhes) ? ` ${corpo.detalhes.join("; ")}.` : "";
    throw new Error(`${corpo.mensagem ?? "A API devolveu um erro."}${detalhes}`);
  }
  return corpo;
}

function criarAvaliacao(dados) {
  return chamarApi("/avaliacoes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(dados),
  });
}

function listarAvaliacoes() {
  return chamarApi("/avaliacoes");
}

function removerAvaliacao(id) {
  return chamarApi(`/avaliacoes/${id}`, { method: "DELETE" });
}

/* ---------- Ficha do paciente ---------- */

function lerFicha() {
  const dados = Object.fromEntries(new FormData(formulario));
  CAMPOS_NUMERICOS.forEach((campo) => { dados[campo] = Number(dados[campo]); });
  CAMPOS_SIM_OU_NAO.forEach((campo) => { dados[campo] = dados[campo] === "sim"; });
  return dados;
}

function preencherFicha(valores) {
  Object.entries(valores).forEach(([campo, valor]) => {
    const controle = formulario.elements[campo];
    controle.value = valor; // funciona para campos de texto, listas e grupos de opções
  });
  atualizarIlustracaoDoEcg();
}

function atualizarIlustracaoDoEcg() {
  const oldpeak = formulario.elements.depressao_st.valueAsNumber;
  const inclinacao = formulario.elements.inclinacao_st.value;
  atualizarEcg(oldpeak, inclinacao);
}

/* ---------- Resultado ---------- */

function criarElemento(etiqueta, texto, classe) {
  const elemento = document.createElement(etiqueta);
  if (texto !== undefined) elemento.textContent = texto;
  if (classe) elemento.className = classe;
  return elemento;
}

function exibirResultado(avaliacao) {
  const comIndicio = avaliacao.resultado === RESULTADO_COM_INDICIO;
  const veredito = criarElemento(
    "p",
    avaliacao.descricao_resultado,
    `veredito ${comIndicio ? "veredito--com-indicio" : "veredito--sem-indicio"}`,
  );
  const orientacao = criarElemento(
    "p",
    comIndicio
      ? "O modelo sugere encaminhar o paciente para investigação cardiológica."
      : "O modelo não encontrou o padrão associado à doença. A decisão clínica continua sendo do profissional.",
  );
  areaResultado.replaceChildren(veredito, orientacao);

  if (avaliacao.probabilidade !== null) {
    const barra = criarElemento("div", undefined, "probabilidade-barra");
    const preenchimento = criarElemento("div");
    preenchimento.style.width = `${avaliacao.probabilidade * 100}%`;
    barra.append(preenchimento);
    barra.setAttribute("aria-hidden", "true");
    const legenda = criarElemento(
      "p",
      `Probabilidade de doença estimada pelo modelo: ${formatoPercentual.format(avaliacao.probabilidade)}`,
      "probabilidade-legenda",
    );
    areaResultado.append(barra, legenda);
  }
  areaResultado.append(criarElemento("p", `Avaliação nº ${avaliacao.id} registrada no histórico.`, "ajuda"));
  areaResultado.scrollIntoView({ block: "nearest" });
}

function exibirErro(mensagem) {
  areaResultado.replaceChildren(criarElemento("p", mensagem, "erro"));
}

function limparResultado() {
  areaResultado.replaceChildren(
    criarElemento("p", "O resultado aparece aqui depois que você avaliar um paciente.", "vazio"),
  );
}

/* ---------- Histórico ---------- */

// As três funções abaixo resumem os dados informados, seguindo os mesmos grupos da ficha

function descreverPaciente(avaliacao) {
  return `${avaliacao.idade} anos, sexo ${ROTULOS.sexo[avaliacao.sexo]}`;
}

function descreverRepouso(avaliacao) {
  const glicemia = avaliacao.glicemia_jejum_alta ? "acima de" : "até";
  return `Pressão de ${avaliacao.pressao_repouso} mm Hg, colesterol de ${avaliacao.colesterol} mg/dL, `
    + `glicemia de jejum ${glicemia} 120 mg/dL, ${ROTULOS.ecg_repouso[avaliacao.ecg_repouso]}`;
}

function descreverEsforco(avaliacao) {
  const angina = avaliacao.angina_exercicio ? "com angina" : "sem angina";
  return `Frequência máxima de ${avaliacao.freq_cardiaca_max} bpm, ${angina}, `
    + `Oldpeak de ${formatoDecimal.format(avaliacao.depressao_st)} `
    + `e segmento ST ${ROTULOS.inclinacao_st[avaliacao.inclinacao_st]}`;
}

function montarLinhaDoHistorico(avaliacao) {
  const comIndicio = avaliacao.resultado === RESULTADO_COM_INDICIO;
  const selo = criarElemento(
    "span",
    comIndicio ? "Com indício" : "Sem indício",
    `selo ${comIndicio ? "selo--com-indicio" : "selo--sem-indicio"}`,
  );
  const celulaResultado = criarElemento("td", undefined, "celula-curta");
  celulaResultado.append(selo);

  const botaoRemover = criarElemento("button", "Remover", "botao-texto");
  botaoRemover.type = "button";
  botaoRemover.dataset.id = avaliacao.id;
  botaoRemover.setAttribute("aria-label", `Remover avaliação nº ${avaliacao.id}`);
  const celulaAcoes = criarElemento("td", undefined, "celula-curta");
  celulaAcoes.append(botaoRemover);

  const linha = document.createElement("tr");
  linha.append(
    criarElemento("td", avaliacao.id, "celula-curta"),
    criarElemento("td", formatoData.format(new Date(avaliacao.data_avaliacao)), "celula-curta"),
    celulaResultado,
    criarElemento("td", descreverPaciente(avaliacao), "celula-curta"),
    criarElemento("td", ROTULOS.tipo_dor_toracica[avaliacao.tipo_dor_toracica], "celula-curta"),
    criarElemento("td", descreverRepouso(avaliacao)),
    criarElemento("td", descreverEsforco(avaliacao)),
    celulaAcoes,
  );
  return linha;
}

async function atualizarHistorico() {
  try {
    const { avaliacoes } = await listarAvaliacoes();
    linhasHistorico.replaceChildren(...avaliacoes.map(montarLinhaDoHistorico));
    historicoVazio.hidden = avaliacoes.length > 0;
  } catch (erro) {
    avisoHistorico.textContent = erro.message;
  }
}

/* ---------- Eventos ---------- */

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  botaoAvaliar.disabled = true;
  avisoHistorico.textContent = "";
  try {
    exibirResultado(await criarAvaliacao(lerFicha()));
    await atualizarHistorico();
  } catch (erro) {
    exibirErro(erro.message);
  } finally {
    botaoAvaliar.disabled = false;
  }
});

formulario.addEventListener("input", atualizarIlustracaoDoEcg);

formulario.addEventListener("reset", () => {
  limparResultado();
  setTimeout(atualizarIlustracaoDoEcg); // os campos só ficam vazios depois que o evento termina
});

formulario.querySelectorAll("[data-exemplo]").forEach((botao) => {
  botao.addEventListener("click", () => preencherFicha(EXEMPLOS[botao.dataset.exemplo]));
});

linhasHistorico.addEventListener("click", async (evento) => {
  const botao = evento.target.closest("button[data-id]");
  if (!botao) return;
  try {
    await removerAvaliacao(botao.dataset.id);
    avisoHistorico.textContent = `Avaliação nº ${botao.dataset.id} removida.`;
    await atualizarHistorico();
  } catch (erro) {
    avisoHistorico.textContent = erro.message;
  }
});

atualizarIlustracaoDoEcg();
atualizarHistorico();
