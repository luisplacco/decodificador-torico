# Como ler os dados

As taxas são frações entre 0 e 1, exceto quando o nome da coluna
indica porcentagem ou partes por milhão (ppm). Por exemplo,
100.000 ppm equivale a 10% de erros. Uma tentativa é uma
história completa de ruído do tamanho definido pela condição.

| Arquivo | Unidade da linha | Reproduzir |
| --- | --- | --- |
| [exato-d3.csv](exato-d3.csv) | Uma dupla de taxas de erro. O risco é a soma exata das classes rejeitadas pelo decodificador em cada síndrome, avaliada em ponto flutuante. | `python -m experimentos.exatos` |
| [caso-d5.json](caso-d5.json) | Uma síndrome de d=5. As quatro posições da lista seguem 00, H, V e H+V. | Mesmo comando do censo exato. |
| [peso-minimo.csv](peso-minimo.csv) | Uma distância e um peso físico, isto é, a quantidade de arestas com erro. | `python -m experimentos.peso_minimo` |
| [piloto.csv](piloto.csv) | Uma condição com 20 mil tentativas. As duas primeiras coortes do plano fornecem o piloto. | `python -m experimentos.painel experimentos/plano.json --coorte piloto --coorte piloto-orientacao --csv dados/piloto.csv` |
| [varredura.csv](varredura.csv) | Uma condição com 400 mil tentativas no estudo isotrópico ou 180 mil no estudo direcional. | Ver o comando abaixo. |
| [temporal.csv](temporal.csv) | Uma combinação de distância, ruído de dados e ruído de medida. Cada tentativa contém d rodadas. | `python -m experimentos.temporal` |
| [condicional.csv](condicional.csv) | Uma amostra de síndromes para estimar o ganho da classe mais provável. | `python -m experimentos.condicional` |
| [raros.csv](raros.csv) | Uma taxa, uma distância e uma proposta de amostragem. O contador de falhas na proposta e o risco estimado têm significados distintos. | `python -m experimentos.raros` |
| [escalonamento.json](escalonamento.json) | Um recorte de ajuste às curvas completas, acompanhado por réplicas de bootstrap. | `python -m experimentos.escalonamento` |

## Colunas de comparação pareada

Em `varredura.csv` e `piloto.csv`, um mesmo erro físico vai para
dois decodificadores, um com custos calibrados pela direção e outro
com custos iguais. As falhas de cada método são `ambas` somada à
respectiva coluna `so_*`. As colunas de Wilson são para o
decodificador calibrado.

Em `temporal.csv`, o princípio é o mesmo. As colunas comparam o
decodificador que usa todo o histórico ao que usa só a última
medida perfeita. A taxa p acumulada já incorpora a paridade dos
erros em todas as rodadas.

Na tabela condicional, `contracoes` conta as avaliações da função
de transferência que não estavam no cache. Os erros padrão são
para o **ganho** em risco, e não para cada risco marginal.

## Varredura completa

Execute a partir da raiz do repositório, com as versões indicadas em
[`requirements.txt`](../requirements.txt). O SQLite mantém os
índices concluídos para que o comando possa retomar após interrupção.

```powershell
python -m experimentos.painel experimentos/plano.json --coorte isotropico --coorte orientacao --csv dados/varredura.csv
python -m experimentos.analisar dados/varredura.csv --principal --saida docs/resultados.md
python -m experimentos.figuras --principal
```

O piloto reutiliza os mesmos índices iniciais. Uma soma de linhas
entre o piloto e a varredura contaria essas tentativas duas vezes.
