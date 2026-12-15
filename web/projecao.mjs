import { D, HORIZONTAL, VERTICAL } from "./toro.mjs";

const VOLTA = 2 * Math.PI;
const RADIANOS = Math.PI / 180;

export function pontoToro(u, v) {
  const r = 1.14 + 0.42 * Math.cos(v);
  return [r * Math.cos(u), r * Math.sin(u), 0.42 * Math.sin(v)];
}

export function pontoDaAresta(a, t) {
  const u = (a.c + (a.eixo === HORIZONTAL ? t : 0)) * VOLTA / D;
  const v = (a.r + (a.eixo === VERTICAL ? t : 0)) * VOLTA / D;
  return [u, v];
}

function rotacionador(azimute, inclinacao) {
  const a = azimute * RADIANOS;
  const b = inclinacao * RADIANOS;
  const ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
  return ([x, y, z]) => {
    const x1 = ca * x - sa * y;
    const y1 = sa * x + ca * y;
    return [x1, cb * y1 - sb * z, sb * y1 + cb * z];
  };
}

function normalToro(u, v) {
  return [Math.cos(u) * Math.cos(v), Math.sin(u) * Math.cos(v), Math.sin(v)];
}

export function desenharToro(canvas, dados) {
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  if (w < 50 || h < 50) return;
  const escala = Math.min(3, window.devicePixelRatio || 1);
  canvas.width = Math.round(w * escala);
  canvas.height = Math.round(h * escala);
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.scale(escala, escala);
  const rotacao = rotacionador(dados.azimute, dados.inclinacao);
  const tamanho = Math.min(w, h) * 0.29;
  const projetar = (u, v) => {
    const [x, y, z] = rotacao(pontoToro(u, v));
    return [w / 2 + tamanho * x, h / 2 - tamanho * y, z];
  };
  const frente = (u, v) => rotacao(normalToro(u, v))[2] >= 0;
  const corAtiva = { erro: "#ab3d26", correcao: "#145b78", residual: "#704381" }[dados.camada];

  const partes = [];
  const fatiasU = 36, fatiasV = 24;
  for (let i = 0; i < fatiasU; i++) {
    const u = i * VOLTA / fatiasU;
    const u2 = (i + 1) * VOLTA / fatiasU;
    for (let j = 0; j < fatiasV; j++) {
      const v = j * VOLTA / fatiasV;
      const v2 = (j + 1) * VOLTA / fatiasV;
      const cantos = [projetar(u, v), projetar(u2, v), projetar(u2, v2), projetar(u, v2)];
      const n = rotacao(normalToro((u + u2) / 2, (v + v2) / 2));
      const luz = 62 + 23 * Math.max(0, -0.28 * n[0] + 0.34 * n[1] + 0.89 * n[2]);
      partes.push({ cantos, profundidade: cantos.reduce((s, p) => s + p[2], 0), luz });
    }
  }
  partes.sort((a, b) => a.profundidade - b.profundidade);
  for (const parte of partes) {
    ctx.beginPath();
    for (const [i, [x, y]] of parte.cantos.entries()) {
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.fillStyle = "hsl(36 27% " + parte.luz + "%)";
    ctx.strokeStyle = ctx.fillStyle;
    ctx.lineWidth = 0.65;
    ctx.fill();
    ctx.stroke();
  }

  for (const visible of [false, true]) {
    for (const a of arestas) {
      const ativa = (dados.mascara & (1 << a.i)) !== 0;
      if (!visible && !ativa) continue;
      ctx.lineWidth = ativa ? 3.8 : 1.3;
      ctx.strokeStyle = ativa ? corAtiva : "#645648";
      ctx.setLineDash(a.classe || !visible ? [3, 3] : []);
      ctx.globalAlpha = visible ? 1 : 0.38;
      ctx.beginPath();
      for (let i = 0; i < 24; i++) {
        if (frente(...pontoDaAresta(a, (i + 0.5) / 24)) !== visible) continue;
        ctx.moveTo(...projetar(...pontoDaAresta(a, i / 24)).slice(0, 2));
        ctx.lineTo(...projetar(...pontoDaAresta(a, (i + 1) / 24)).slice(0, 2));
      }
      ctx.stroke();
    }
  }
  ctx.globalAlpha = 1;
  ctx.setLineDash([]);
  for (let r = 0; r < D; r++) {
    for (let c = 0; c < D; c++) {
      const u = c * VOLTA / D;
      const v = r * VOLTA / D;
      if (!frente(u, v)) continue;
      const [x, y] = projetar(u, v);
      const impar = Boolean(dados.sindrome & (1 << (r * D + c)));
      ctx.fillStyle = impar ? "#6f2d1e" : "#fffbf2";
      ctx.strokeStyle = "#5b5046";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(x, y, impar ? 5 : 3.5, 0, VOLTA);
      ctx.fill();
      ctx.stroke();
    }
  }
  canvas.setAttribute("aria-label", "Projeção do toro. A camada " + dados.camada + " mostra "
    + dados.mascara.toString(2).replace(/0/g, "").length + " arestas selecionadas.");
}
