// Grade 3×3. A ordem de bits e as costuras seguem torico/rede.py.
export const D = 3;
export const HORIZONTAL = 0;
export const VERTICAL = 1;
const N = D * D;
const vertice = (r, c) => (r % D) * D + (c % D);

export const arestas = Array.from({ length: 2 * N }, (_, i) => {
  const eixo = Math.floor(i / N);
  const r = Math.floor((i % N) / D);
  const c = i % D;
  const origem = vertice(r, c);
  const destino = eixo === HORIZONTAL ? vertice(r, c + 1) : vertice(r + 1, c);
  const classe = eixo === HORIZONTAL ? Number(c === D - 1) : 2 * Number(r === D - 1);
  return { i, eixo, r, c, classe, sindrome: (1 << origem) ^ (1 << destino) };
});

export function medir(erro) {
  let sindrome = 0;
  let classe = 0;
  for (const a of arestas) {
    if (!(erro & (1 << a.i))) continue;
    sindrome ^= a.sindrome;
    classe ^= a.classe;
  }
  return { sindrome, classe };
}

export function montarCenso() {
  const censo = Array.from({ length: 1 << N }, () =>
    Array.from({ length: 4 }, () => new Map()));
  const lado = N + 1;
  let erro = 0;
  let h = 0;
  let v = 0;
  let sindrome = 0;
  let classe = 0;
  for (let j = 0; j < 1 << arestas.length; j++) {
    if (j) {
      const bit = j & -j;
      const a = arestas[31 - Math.clz32(bit)];
      const passo = erro & bit ? -1 : 1;
      if (a.eixo === HORIZONTAL) h += passo;
      else v += passo;
      erro ^= bit;
      sindrome ^= a.sindrome;
      classe ^= a.classe;
    }
    const histograma = censo[sindrome][classe];
    const k = lado * h + v;
    if (!histograma.has(k)) histograma.set(k, { h, v, n: 0, exemplo: erro });
    const item = histograma.get(k);
    item.n++;
    item.exemplo = Math.min(item.exemplo, erro);
  }
  return censo;
}

export function avaliarSindrome(censo, sindrome, ph, pv) {
  if (!(ph > 0 && ph < 0.5 && pv > 0 && pv < 0.5)) throw new RangeError("Taxa inválida.");
  const pesoH = Math.log((1 - ph) / ph);
  const pesoV = Math.log((1 - pv) / pv);
  const classes = censo[sindrome].map((histograma, classe) => {
    let massa = 0;
    let custo = Infinity;
    let cadeia = null;
    let peso = 0;
    for (const { h, v, n, exemplo } of histograma.values()) {
      massa += n * ph ** h * (1 - ph) ** (N - h) * pv ** v * (1 - pv) ** (N - v);
      const novoCusto = h * pesoH + v * pesoV;
      if (novoCusto < custo - 1e-12 || (Math.abs(novoCusto - custo) <= 1e-12 && exemplo < cadeia)) {
        custo = novoCusto;
        cadeia = exemplo;
        peso = h + v;
      }
    }
    return { classe, massa, custo, cadeia, peso };
  });
  const total = classes.reduce((soma, cada) => soma + cada.massa, 0);
  if (total === 0) throw new RangeError("Síndrome impossível.");
  const ml = classes.reduce((melhor, atual) => atual.massa > melhor.massa + 1e-15 ? atual : melhor);
  const mw = classes.reduce((melhor, atual) => atual.custo < melhor.custo - 1e-12 ? atual : melhor);
  return { classes, ml: ml.classe, mw: mw.classe, total };
}
