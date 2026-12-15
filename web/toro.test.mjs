import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { arestas, avaliarSindrome, medir, montarCenso } from "./toro.mjs";
import { pontoDaAresta, pontoToro } from "./projecao.mjs";

const censo = montarCenso();
test("toda cadeia foi contada e registrada sob a própria síndrome", () => {
  let total = 0;
  for (const [sindrome, classes] of censo.entries()) {
    for (const [classe, histograma] of classes.entries()) {
      for (const { exemplo, n } of histograma.values()) {
        assert.deepEqual(medir(exemplo), { sindrome, classe });
        total += n;
      }
    }
  }
  assert.equal(total, 262144);
});

test("síndrome 238 separa as duas decisões sem empate no peso entre vencedora e perdedora", () => {
  const { ml, mw, classes } = avaliarSindrome(censo, 238, 0.1, 0.1);
  assert.equal(ml, 0);
  assert.notEqual(mw, ml);
  assert.equal(classes[ml].peso, 4);
  assert.equal(classes[mw].peso, 3);
  assert.ok(classes[ml].massa > classes[mw].massa);
});

test("a troca de caminho pode preservar a síndrome e inverter a classe", () => {
  assert.equal(medir(3).sindrome, medir(4).sindrome);
  assert.deepEqual(medir(3 ^ 4), { sindrome: 0, classe: 1 });
});

test("o risco agregado do navegador reproduz o censo independente em Python", () => {
  const arquivo = new URL("../dados/exato-d3.csv", import.meta.url);
  const linhas = readFileSync(arquivo, "utf8").trim().split(/\r?\n/).slice(1);
  for (const linha of linhas) {
    const [h, v, esperado] = linha.split(",").map(Number);
    let risco = 0;
    for (const [s, classes] of censo.entries()) {
      if (classes[0].size === 0) continue;
      const { classes: pesos, ml } = avaliarSindrome(censo, s, h / 1e6, v / 1e6);
      risco += pesos.reduce((soma, classe) => soma + (classe.classe === ml ? 0 : classe.massa), 0);
    }
    assert.ok(Math.abs(risco - esperado) < 1e-10, linha);
  }
});

test("a projeção fecha ambas as costuras nas mesmas pontas da grade discreta", () => {
  for (const aresta of arestas) {
    const [p, q] = [pontoToro(...pontoDaAresta(aresta, 0)), pontoToro(...pontoDaAresta(aresta, 1))];
    const proxima = arestas.find(a => a.eixo === aresta.eixo
      && a.r === (aresta.r + (aresta.eixo === 1 ? 1 : 0)) % 3
      && a.c === (aresta.c + (aresta.eixo === 0 ? 1 : 0)) % 3);
    const inicio = pontoToro(...pontoDaAresta(proxima, 0));
    assert.ok(q.every((v, i) => Math.abs(v - inicio[i]) < 1e-12));
    assert.ok(p.some((v, i) => Math.abs(v - q[i]) > 0.2));
  }
});
