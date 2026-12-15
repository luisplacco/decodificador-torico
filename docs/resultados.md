# Varredura principal

78 condições. com 27.900.000 tentativas.

![Curva de falha lógica e comparação dos pesos por direção.](figuras/varredura.png)

O risco lógico é a chance de falha em pelo menos um dos dois bits lógicos. Os intervalos de Wilson são pontuais, com 95% de confiança.

## Ruído isotrópico

| Ruído por aresta | d=3 | d=17 | d=31 |
|---:|---:|---:|---:|
| 5,50% | 7,40% (7,32% a 7,48%) | 0,13% (0,12% a 0,15%) | 0,00% (0,00% a 0,00%) |
| 7,50% | 13,55% (13,45% a 13,66%) | 2,84% (2,78% a 2,89%) | 0,58% (0,56% a 0,61%) |
| 9,00% | 18,89% (18,77% a 19,01%) | 11,50% (11,40% a 11,60%) | 7,05% (6,97% a 7,13%) |
| 9,70% | 21,39% (21,26% a 21,52%) | 18,57% (18,45% a 18,69%) | 15,48% (15,37% a 15,60%) |
| 10,00% | 22,63% (22,50% a 22,76%) | 21,94% (21,81% a 22,07%) | 20,50% (20,37% a 20,62%) |
| 10,30% | 23,79% (23,66% a 23,92%) | 25,55% (25,42% a 25,69%) | 25,93% (25,80% a 26,07%) |
| 10,60% | 24,83% (24,70% a 24,97%) | 29,29% (29,14% a 29,43%) | 31,54% (31,40% a 31,69%) |
| 11,20% | 27,29% (27,15% a 27,43%) | 37,09% (36,94% a 37,24%) | 43,12% (42,97% a 43,27%) |
| 12,50% | 32,15% (32,00% a 32,29%) | 52,15% (52,00% a 52,31%) | 62,48% (62,33% a 62,63%) |

As curvas de distâncias finitas podem se cruzar. A tabela descreve essa transição nos dados, sem ajustar um limiar.

## Pesos por direção em d=31

| Erro H | Erro V | Uniforme | Calibrado | Redução absoluta e intervalo pareado de 95% |
|---:|---:|---:|---:|---:|
| 5,00% | 15,00% | 21,10% | 10,05% | 11,05 p.p. (10,86 a 11,24) |
| 7,00% | 14,00% | 29,82% | 20,94% | 8,88 p.p. (8,69 a 9,08) |
| 14,00% | 7,00% | 29,76% | 20,93% | 8,83 p.p. (8,64 a 9,03) |

O intervalo pareado usa a aproximação normal sobre a diferença por tentativa. Uma tentativa em que só o uniforme falha contribui +1. Uma em que só o calibrado falha contribui −1. As demais contribuem zero.
