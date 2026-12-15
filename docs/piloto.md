# Piloto

78 condições. com 1.560.000 tentativas.

![Curva de falha lógica e comparação dos pesos por direção.](figuras/piloto.png)

O risco lógico é a chance de falha em pelo menos um dos dois bits lógicos. Os intervalos de Wilson são pontuais, com 95% de confiança.

## Ruído isotrópico

| Ruído por aresta | d=3 | d=17 | d=31 |
|---:|---:|---:|---:|
| 5,50% | 7,56% (7,21% a 7,94%) | 0,12% (0,08% a 0,18%) | 0,00% (0,00% a 0,02%) |
| 7,50% | 13,41% (12,94% a 13,89%) | 2,86% (2,64% a 3,11%) | 0,56% (0,47% a 0,67%) |
| 9,00% | 18,73% (18,20% a 19,28%) | 11,48% (11,05% a 11,93%) | 6,89% (6,55% a 7,25%) |
| 9,70% | 21,84% (21,27% a 22,42%) | 18,66% (18,13% a 19,21%) | 15,77% (15,27% a 16,28%) |
| 10,00% | 22,83% (22,25% a 23,42%) | 22,45% (21,88% a 23,04%) | 20,46% (19,91% a 21,02%) |
| 10,30% | 23,87% (23,28% a 24,47%) | 25,55% (24,96% a 26,16%) | 25,97% (25,37% a 26,59%) |
| 10,60% | 25,05% (24,45% a 25,65%) | 29,23% (28,60% a 29,86%) | 31,64% (30,99% a 32,28%) |
| 11,20% | 27,24% (26,63% a 27,86%) | 37,55% (36,88% a 38,22%) | 42,78% (42,10% a 43,47%) |
| 12,50% | 32,25% (31,61% a 32,90%) | 52,40% (51,70% a 53,09%) | 62,47% (61,80% a 63,14%) |

As curvas de distâncias finitas podem se cruzar. A tabela descreve essa transição nos dados, sem ajustar um limiar.

## Pesos por direção em d=31

| Erro H | Erro V | Uniforme | Calibrado | Redução absoluta e intervalo pareado de 95% |
|---:|---:|---:|---:|---:|
| 5,00% | 15,00% | 21,18% | 10,04% | 11,14 p.p. (10,56 a 11,73) |
| 7,00% | 14,00% | 29,72% | 20,84% | 8,88 p.p. (8,29 a 9,47) |
| 14,00% | 7,00% | 29,75% | 20,91% | 8,84 p.p. (8,25 a 9,43) |

O intervalo pareado usa a aproximação normal sobre a diferença por tentativa. Uma tentativa em que só o uniforme falha contribui +1. Uma em que só o calibrado falha contribui −1. As demais contribuem zero.
