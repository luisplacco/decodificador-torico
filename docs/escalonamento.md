# O que muda ao ajustar o cruzamento?

As curvas de erro lógico se cruzam perto da região de transição.
A posição aparente pode mudar com as distâncias disponíveis, com
a faixa de taxas usada e com as correções de tamanho finito.
Ajustamos quatro recortes da mesma varredura de medição perfeita.

## Modelo local

Para taxa p em milésimos e distância d, usamos

```text
x = (1000p − 1000p_c) (d/17)^η
logit(P_falha) = a + b x + c x² + g (17/d).
```

O termo g fica fixo em zero no primeiro recorte. No restante, ele
absorve uma correção empírica de ordem 1/d. A aproximação quadrática
vale na janela ajustada. Para cada ponto, a contagem de falhas
segue uma verossimilhança binomial. Usamos o desvio em relação ao
modelo saturado para comparar a adequação de cada recorte.

Cada recorte gera 240 réplicas binomiais a partir da própria
curva ajustada. Reajustamos os parâmetros a cada réplica. O
intervalo de p_c capta a incerteza de amostragem **condicional ao
modelo**. A sensibilidade entre recortes e a adequação do ajuste
são verificações diferentes. Uma cauda pequena do desvio sinaliza
que os dados se afastam do modelo além da dispersão esperada.

O objetivo é testar a estabilidade de um ajuste local. Os
recortes reutilizam pontos e não são validações independentes.
O termo de correção, o expoente efetivo e o intervalo de p
escolhido também afetam o parâmetro ajustado. A prática de
reescalar as curvas vem dos estudos de transição do código
tórico. [Wang, Harrington e Preskill](https://arxiv.org/abs/quant-ph/0207088)

## Resultado

| Recorte de ruído | Distância mínima | p_c ajustado | Intervalo condicional de 95% | Cauda do desvio |
| --- | ---: | ---: | ---: | ---: |
| 9% a 11,2%, sem correção | 9 | 10,227% | 10,220% a 10,234% | 0,008 |
| 9% a 11,2%, com correção | 9 | 10,267% | 10,247% a 10,291% | 0,104 |
| 9,7% a 10,6%, com correção | 13 | 10,278% | 10,227% a 10,338% | 0,585 |
| 9% a 11,2%, com correção | 17 | 10,252% | 10,163% a 10,345% | 0,033 |

A janela larga sem correção produziu o intervalo mais estreito e
um desvio pouco compatível com suas réplicas. Com a correção e a
janela estreita, o intervalo alarga e a discrepância deixa de ser
atípica. As curvas sustentam uma transição perto de 10,3% neste
modelo, com precisão dependente da escolha de recorte.

## Reproduzir

```powershell
python -m experimentos.escalonamento
```

O resumo completo de cada recorte fica em
[`dados/escalonamento.json`](../dados/escalonamento.json).
