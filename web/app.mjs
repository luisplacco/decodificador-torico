const buscar = id => document.getElementById(id);
const escrever = (id, valor) => { buscar(id).textContent = valor; };
const fmt = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
const inteiro = new Intl.NumberFormat("pt-BR");
const pct = valor => fmt.format(valor * 100) + "%";
const censo = montarCenso();
const grade = buscar("rede");
const nomesClasse = ["00", "H", "V", "H + V"];
const ponto = i => (8 + 28 * i) + "%";
let erro = 3;
let camada = "residual";
let vistaToro = false;
let dadosToro;

function renderizarToro() {
  if (!vistaToro || !dadosToro) return;
  desenharToro(buscar("toro-3d"), {
    ...dadosToro, azimute: buscar("azimute").valueAsNumber,
    inclinacao: buscar("inclinacao").valueAsNumber,
  });
}

function no(x, y) {
  const vert = document.createElement("div");
  const copia = x === D || y === D;
  vert.className = copia ? "no copia" : "no";
  vert.style.top = ponto(y);
  vert.style.left = ponto(x);
  vert.setAttribute("aria-hidden", "true");
  vert.dataset.vertice = String((y % D) * D + x % D);
  const legenda = document.createElement("span");
  legenda.textContent = (y % D) + "," + (x % D);
  vert.append(legenda);
  return vert;
}

const elementosArestas = arestas.map(a => {
  const botao = document.createElement("button");
  const h = a.eixo === HORIZONTAL;
  botao.type = "button";
  botao.className = "aresta " + (h ? "h" : "v") + (a.classe ? " costura" : "");
  botao.style.top = ponto(a.r + (h ? 0 : 0.5));
  botao.style.left = ponto(a.c + (h ? 0.5 : 0));
  botao.setAttribute("aria-label", (h ? "Horizontal" : "Vertical") + " " + a.r + "," + a.c
    + (a.classe ? ", costura" : ""));
  botao.addEventListener("click", () => {
    erro ^= 1 << a.i;
    mostrar();
  });
  grade.append(botao);
  return botao;
});
const nos = [];
for (let y = 0; y <= D; y++) {
  for (let x = 0; x <= D; x++) {
    if (x === D && y === D) continue;
    const elemento = no(x, y);
    nos.push(elemento);
    grade.append(elemento);
  }
}

function mostrarTabela(estimativa, escolhida) {
  buscar("classes").replaceChildren(...estimativa.classes.map(item => {
    const linha = document.createElement("tr");
    linha.classList.toggle("melhor", escolhida === item.classe);
    const classe = document.createElement("th");
    classe.scope = "row";
    classe.textContent = nomesClasse[item.classe];
    const peso = document.createElement("td");
    peso.textContent = String(item.peso);
    const massa = document.createElement("td");
    massa.className = "massa";
    const legenda = document.createElement("span");
    legenda.textContent = pct(item.massa / estimativa.total);
    const barra = document.createElement("meter");
    barra.min = 0;
    barra.max = 1;
    barra.value = item.massa / estimativa.total;
    barra.setAttribute("aria-label", "Probabilidade da classe " + nomesClasse[item.classe]);
    massa.append(legenda, barra);
    linha.append(classe, peso, massa);
    return linha;
  }));
}

function mostrar() {
  const ph = buscar("ph").valueAsNumber / 100;
  const pv = buscar("pv").valueAsNumber / 100;
  const { sindrome } = medir(erro);
  const estimativa = avaliarSindrome(censo, sindrome, ph, pv);
  const escolhida = estimativa[buscar("regra").value];
  const correcao = estimativa.classes[escolhida].cadeia;
  const residual = erro ^ correcao;
  const { classe: classeResidual } = medir(residual);
  const visivel = { erro, correcao, residual }[camada];
  const falha = classeResidual !== 0;
  escrever("ph-valor", pct(ph));
  escrever("pv-valor", pct(pv));
  escrever("sindrome", "síndrome 0x" + sindrome.toString(16).padStart(3, "0"));
  mostrarTabela(estimativa, escolhida);
  grade.dataset.camada = camada;
  for (const [i, elemento] of elementosArestas.entries()) {
    const ativo = (visivel & (1 << i)) !== 0;
    elemento.classList.toggle("ativo", ativo);
    elemento.setAttribute("aria-pressed", String(ativo));
    elemento.disabled = camada !== "erro";
  }
  for (const vert of nos) {
    // Na camada residual a grade mostra a síndrome depois da correção.
    vert.classList.toggle("impar", camada !== "residual" && Boolean(sindrome & (1 << Number(vert.dataset.vertice))));
  }
  for (const botao of document.querySelectorAll("[data-camada]")) {
    botao.setAttribute("aria-pressed", String(botao.dataset.camada === camada));
  }
  dadosToro = { camada, mascara: visivel, sindrome: camada === "residual" ? 0 : sindrome };
  renderizarToro();
  escrever("instrucao-grade", vistaToro ? "Gire o toro para seguir as arestas pelas costuras. Use a grade plana para injetar erros." : {
    erro: "Clique nas arestas. Os pontos cheios são os vértices ímpares. As linhas tracejadas atravessam as costuras.",
    correcao: "Arestas escolhidas para corrigir as mesmas pontas. Selecione Editar erro para mudar a amostra.",
    residual: "Erro e correção sobrepostos por XOR. As pontas sumiram. Verifique se sobrou um caminho pela costura."
  }[camada]);
  buscar("resultado").classList.toggle("falha", falha);
  const decisao = "Classe escolhida " + nomesClasse[escolhida] + " · " + (falha
    ? "Falha lógica. O residual cruza a costura " + nomesClasse[classeResidual] + " em paridade ímpar."
    : "Estado lógico preservado. O residual cruza cada costura um número par de vezes.");
  escrever("resultado", decisao);
}

for (const botao of document.querySelectorAll("[data-camada]")) {
  botao.addEventListener("click", () => { camada = botao.dataset.camada; mostrar(); });
}
for (const id of ["ph", "pv", "regra"]) buscar(id).addEventListener("input", mostrar);
buscar("vista-toro").addEventListener("click", () => {
  vistaToro = !vistaToro;
  buscar("vista-toro").setAttribute("aria-pressed", String(vistaToro));
  buscar("projecao").hidden = !vistaToro;
  grade.hidden = vistaToro;
  mostrar();
});
for (const id of ["azimute", "inclinacao"]) buscar(id).addEventListener("input", renderizarToro);
new ResizeObserver(renderizarToro).observe(buscar("projecao"));

function aplicar(mascara) {
  erro = mascara;
  camada = vistaToro ? "residual" : "erro";
  buscar("ph").value = 10;
  buscar("pv").value = 10;
  buscar("regra").value = "mw";
  mostrar();
}
buscar("atalho-costura").addEventListener("click", () => aplicar(3));
buscar("atalho-degenerescencia").addEventListener("click", () => {
  const estimativa = avaliarSindrome(censo, 238, 0.1, 0.1);
  aplicar(estimativa.classes[estimativa.ml].cadeia);
});
buscar("limpar").addEventListener("click", () => aplicar(0));

mostrar();
