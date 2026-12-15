# Estado do projeto

A versão 1.0 reúne a geometria do código tórico, a enumeração
independente por Gray e plaquetas, o cálculo por transferência para
uma síndrome, o emparelhamento com PyMatching e as duas vistas do
laboratório offline. A varredura principal de 27,9 milhões de
tentativas está em `dados/varredura.csv`. O piloto reutiliza
os dois primeiros lotes de cada condição.

- `python -m unittest discover -s tests -v` e `node --test web/toro.test.mjs`
  conferem o motor e a bancada.
- `python -m experimentos.exatos` regenera a contagem publicada para d=3
  e o caso condicional de d=5.
- `python -m experimentos.painel experimentos/plano.json` executa ou retoma
  o plano principal. Use o mesmo arquivo SQLite e a mesma semente para
  retomar. Consulte as instruções do README para exportar os dados.
- `node web/build.mjs` gera `dist/torico.html`. Compare o SHA-256 local
  com o arquivo da release e com a página publicada na branch
  `gh-pages`.
- `dados/README.md` descreve os comandos de cada estudo. As medidas
  ruidosas, a soma de classes e os eventos raros têm seus próprios
  relatórios e CSVs. A comparação principal foi validada contra o
  plano e as contagens de falhas pareadas.
