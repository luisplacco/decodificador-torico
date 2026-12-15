# Estado do projeto

A primeira versão reúne a geometria do código tórico, a enumeração
independente por Gray e plaquetas, o cálculo por transferência para
uma síndrome, o emparelhamento com PyMatching e o laboratório offline.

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
