"use strict";

/*
 * Ilustração esquemática de um batimento no eletrocardiograma.
 * O trecho destacado (segmento ST) é redesenhado conforme o Oldpeak e a inclinação
 * informados na ficha, para tornar esses dois campos mais fáceis de entender.
 */

const ECG = {
  PIXELS_POR_UNIDADE: 4, // cada quadro menor do papel equivale a uma unidade de Oldpeak
  LINHA_DE_BASE: 100,
  DESVIO_DA_INCLINACAO: 1.2,
  OLDPEAK_MINIMO: -4,
  OLDPEAK_MAXIMO: 8,
  INICIO_DO_ST: 146,
  FIM_DO_ST: 190,
};

// Multiplicadores do desvio aplicado no início e no fim do segmento ST
const DESVIOS_POR_INCLINACAO = {
  Up: [1, -1],
  Flat: [0, 0],
  Down: [-1, 1],
};

const NOMES_DAS_INCLINACOES = {
  Up: "ascendente",
  Flat: "plano",
  Down: "descendente",
};

const formatoOldpeak = new Intl.NumberFormat("pt-BR", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

function calcularAlturasDoSegmentoSt(oldpeak, inclinacao) {
  const oldpeakLimitado = Math.min(Math.max(oldpeak, ECG.OLDPEAK_MINIMO), ECG.OLDPEAK_MAXIMO);
  const [desvioInicial, desvioFinal] = DESVIOS_POR_INCLINACAO[inclinacao] ?? [0, 0];
  const converterEmAltura = (unidades) => ECG.LINHA_DE_BASE + unidades * ECG.PIXELS_POR_UNIDADE;
  return {
    inicio: converterEmAltura(oldpeakLimitado + desvioInicial * ECG.DESVIO_DA_INCLINACAO),
    fim: converterEmAltura(oldpeakLimitado + desvioFinal * ECG.DESVIO_DA_INCLINACAO),
  };
}

function descreverSegmentoSt(oldpeak, inclinacao) {
  if (!Number.isFinite(oldpeak) || !(inclinacao in NOMES_DAS_INCLINACOES)) {
    return "Informe o Oldpeak e a inclinação para ver o segmento ST.";
  }
  let posicao = "sobre a linha de base";
  if (oldpeak > 0) posicao = "abaixo da linha de base";
  if (oldpeak < 0) posicao = "acima da linha de base";
  return `Segmento ST ${NOMES_DAS_INCLINACOES[inclinacao]}, com Oldpeak de ${formatoOldpeak.format(oldpeak)} (${posicao}).`;
}

function atualizarEcg(oldpeak, inclinacao) {
  const base = ECG.LINHA_DE_BASE;
  const alturas = calcularAlturasDoSegmentoSt(Number.isFinite(oldpeak) ? oldpeak : 0, inclinacao);

  // Linha de base, onda P, complexo QRS e descida até o início do segmento ST
  document.getElementById("ecg-antes-do-st").setAttribute(
    "d",
    `M0 ${base} H56 Q72 ${base - 16} 88 ${base} H110 L116 ${base + 6} L126 ${base - 72} L136 ${base + 18} L${ECG.INICIO_DO_ST} ${alturas.inicio}`,
  );
  document.getElementById("ecg-segmento-st").setAttribute(
    "d",
    `M${ECG.INICIO_DO_ST} ${alturas.inicio} L${ECG.FIM_DO_ST} ${alturas.fim}`,
  );
  // Onda T e retorno à linha de base
  document.getElementById("ecg-depois-do-st").setAttribute(
    "d",
    `M${ECG.FIM_DO_ST} ${alturas.fim} Q216 ${alturas.fim - 44} 244 ${base} H360`,
  );
  document.getElementById("ecg-legenda").textContent = descreverSegmentoSt(oldpeak, inclinacao);
}
