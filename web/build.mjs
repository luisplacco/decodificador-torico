import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";

const pasta = new URL("../", import.meta.url);
const ler = caminho => readFileSync(new URL(caminho, pasta), "utf8");
const completo = existsSync(new URL("dados/varredura.csv", pasta));
const arquivo = completo ? "varredura.csv" : "piloto.csv";
const linhas = ler("dados/" + arquivo).trim().split(/\r?\n/).slice(1);
const isotropicos = linhas
  .map(linha => linha.split(","))
  .filter(([coorte]) => coorte === (completo ? "isotropico" : "piloto"))
  .map(([, d, ph, , n, falhas, , , , , inf, sup]) => ({
    d: Number(d), x: Number(ph) / 1e6, y: Number(falhas) / Number(n),
    inf: Number(inf), sup: Number(sup), n: Number(n)
  }));
if (isotropicos.length !== 63) throw new Error("Esperadas as 63 condições isotrópicas.");
const resultados = { rotulo: completo ? "varredura principal" : "piloto", arquivo,
  n: isotropicos[0].n, isotropicos };
const trechos = ["web/toro.mjs", "web/projecao.mjs", "web/app.mjs", "web/curva.mjs"]
  .map(caminho => ler(caminho).replace(/^import .*;\r?\n/gm, "").replace(/^export /gm, ""));
const js = '"use strict";\nconst resultados = ' + JSON.stringify(resultados) + ";\n" + trechos.join("\n");
const html = ler("web/index.html").replace("/* CSS */", () => ler("web/estilo.css"))
  .replace("/* JS */", () => js);
mkdirSync(new URL("dist/", pasta), { recursive: true });
writeFileSync(new URL("dist/torico.html", pasta), html);
console.log("Abra dist/torico.html no navegador.");
