const curva = buscar("curva");
const dadosPorDistancia = Map.groupBy(resultados.isotropicos, p => p.d);
const cores = ["#195f83","#a5382a","#15725c","#735086","#466b22","#885417","#32313a"];
const visiveis = new Set([3, 9, 17, 31]);

function desenhar() {
  if (curva.clientWidth < 80 || !dadosPorDistancia.size) return;
  const largura = curva.clientWidth;
  const altura = curva.clientHeight;
  const escala = Math.min(3, window.devicePixelRatio || 1);
  curva.width = Math.round(largura * escala);
  curva.height = Math.round(altura * escala);
  const ctx = curva.getContext("2d");
  if (!ctx) return;
  ctx.scale(escala, escala);
  const coordenadas = [...dadosPorDistancia.values()].flat();
  const taxas = [...new Set(coordenadas.map(p => p.x))].sort((a,b) => a-b);
  const maxY = Math.ceil(Math.max(...coordenadas.map(p => p.sup)) * 10) / 10;
  const infX = taxas[0];
  const supX = taxas[taxas.length - 1];
  const x = p => 45 + (p - infX) / (supX - infX) * (largura - 65);
  const y = p => 12 + (1 - p / maxY) * (altura - 42);
  ctx.font = "12px Consolas, monospace";
  ctx.textBaseline = "middle";
  for (let i = 0; i <= 5; i++) {
    const p = maxY * i / 5;
    ctx.beginPath();
    ctx.strokeStyle = "#d9cfc0";
    ctx.moveTo(x(infX), y(p));
    ctx.lineTo(x(supX), y(p));
    ctx.stroke();
    ctx.fillStyle = "#5b5046";
    ctx.fillText(pct(p), 0, y(p));
  }
  for (const taxa of taxas.filter((_, i) => largura >= 690 || i % 2 === 0)) {
    ctx.textAlign = "center";
    ctx.fillText(pct(taxa), x(taxa), altura - 10);
  }
  for (const [i, [d, pontos]] of [...dadosPorDistancia].entries()) {
    if (!visiveis.has(d)) continue;
    const cor = cores[i];
    ctx.beginPath();
    ctx.strokeStyle = cor;
    ctx.lineWidth = 2;
    pontos.forEach(({ x: taxa, y: risco }, j) => {
      if (j === 0) ctx.moveTo(x(taxa), y(risco));
      else ctx.lineTo(x(taxa), y(risco));
    });
    ctx.stroke();
    ctx.lineWidth = 1;
    ctx.fillStyle = cor;
    for (const ponto of pontos) {
      const xx = x(ponto.x);
      ctx.beginPath();
      ctx.moveTo(xx, y(ponto.inf));
      ctx.lineTo(xx, y(ponto.sup));
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(xx, y(ponto.y), 3, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  const legenda = [...dadosPorDistancia].filter(([d]) => visiveis.has(d)).map(([d,pontos]) =>
    "distância " + d + ", " + pct(pontos[0].y) + " de falha no menor ruído e "
    + pct(pontos[pontos.length - 1].y) + " no maior");
  curva.setAttribute("aria-label", "Falha lógica por taxa de erro por aresta, " + legenda.join("; "));
}

for (const [i, d] of [...dadosPorDistancia.keys()].entries()) {
  const botao = document.createElement("button");
  botao.type = "button";
  botao.textContent = "d = " + d;
  botao.setAttribute("aria-pressed", String(visiveis.has(d)));
  botao.style.borderBottom = "3px solid " + cores[i];
  botao.addEventListener("click", () => {
    if (visiveis.has(d)) visiveis.delete(d);
    else visiveis.add(d);
    botao.setAttribute("aria-pressed", String(visiveis.has(d)));
    desenhar();
  });
  buscar("distancias").append(botao);
}
escrever("amostras", inteiro.format(resultados.n) + " por ponto · " + resultados.rotulo);
buscar("csv").href = "https://github.com/luisplacco/decodificador-torico/blob/main/dados/" + resultados.arquivo;
new ResizeObserver(desenhar).observe(curva);
desenhar();
