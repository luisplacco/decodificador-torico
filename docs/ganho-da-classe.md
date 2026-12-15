# Quanto vale somar todas as cadeias?

Para uma síndrome s, seja P(c|s) a probabilidade condicional de
cada uma das quatro classes. A classe ótima cₘₗ maximiza P(c|s).
O emparelhamento escolhe uma classe cₘw pelo custo da cadeia
individual. A diferença de risco condicionada à síndrome é

```text
ganho(s) = P(cₘₗ | s) − P(cₘw | s).
```

O ganho é não negativo. Ele pode ser zero mesmo quando as duas
escolhas diferem, se as probabilidades empatam. A simples contagem
de decisões diferentes não mede o ganho de decodificação.

## Somar as classes diminui a variância

Um experimento direto amostra um erro e registra a diferença dos
indicadores de falha dos dois decodificadores. Por tentativa, esse
valor vale −1, 0 ou +1. Para a mesma síndrome, tome a média exata
do valor sobre todas as classes possíveis. Essa média é ganho(s).

Nos dois experimentos, a esperança total é a mesma. A lei da
variância total separa a variância pela síndrome da variância
que sobra dentro de cada síndrome. O estimador condicional
elimina a segunda parte. Essa técnica é conhecida como
Rao–Blackwellização.

A amostra ainda precisa cobrir síndromes representativas. As
médias publicadas não viram riscos incondicionais exatos só porque
cada contração individual é calculada sem Monte Carlo. O CSV
registra o erro padrão amostral dos dois métodos. Os números
são pontuais e o ensaio em d=9 tem uma amostra pequena.

[Contagens e estimativas](../dados/condicional.csv)

Em d=5, com ruído isotrópico de 10%, a média condicional encontrou
ganho de 0,73 ponto percentual. O erro padrão caiu de 0,26 para 0,053
ponto percentual ao integrar as classes. Em d=3, a média condicional
de 0,01819 ponto percentual também se aproxima do ganho exato de
0,01809 ponto, que conhecemos por enumeração.

## Um exemplo que cabe no navegador

Com d=3, 10% de ruído e síndrome 0x0ee, as classes H e V têm
cadeias de três arestas. A classe 00 começa com quatro arestas,
mas agrega cerca de 35,30% da massa condicional, contra 31,55%
de cada classe H e V. Assim, mesmo concedendo o melhor desempate
ao emparelhamento, ele fica cerca de 3,75 pontos percentuais
abaixo naquele caso.

No risco agregado de todas as síndromes d=3 com a mesma taxa,
a diferença é muito menor: cerca de 0,018 ponto percentual.
No [censo exato](../dados/exato-d3.csv), a classe mais provável
tem 22,5927% de falha e o PyMatching calibrado tem 22,6108%.
O contraste é um exemplo de por que convém separar o tamanho
de um efeito condicional da frequência dos casos onde ele ocorre.
