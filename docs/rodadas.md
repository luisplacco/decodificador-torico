# Decodificar quando as medidas também erram

Na varredura de uma rodada, as pontas de uma cadeia aparecem numa
síndrome confiável. A referência de espaço-tempo usa medidas ruidosas
até a penúltima rodada e uma medida perfeita no fim.

## Pares de mudanças no tempo

O estado começa sem erros. Na rodada t, Eₜ é o novo conjunto de
erros Z. Sua borda é H Eₜ. A mensagem sₜ observada naquele instante
é a síndrome acumulada, alterada pelos erros de medida mₜ. Compare
a mensagem com a anterior para obter os detectores Dₜ.

```text
Dₜ = sₜ ⊕ sₜ₋₁ = H Eₜ ⊕ mₜ ⊕ mₜ₋₁
```

Uma falha de dado altera dois vértices na mesma rodada. Uma falha
de medida no vértice v altera o detector de v em duas rodadas
consecutivas. O grafo tem, portanto, arestas espaciais dentro de
cada fatia e arestas temporais entre fatias. Os erros de medida
contribuem para as diferenças observadas, mas não atravessam as
costuras lógicas no espaço.

## Comparação

O decodificador temporal recebe o histórico inteiro. O comparador
recebe só a última síndrome perfeita. Ele usa a probabilidade
correta de uma paridade ímpar após T rodadas independentes,
pₐ = [1−(1−2p)ᵀ]/2. Assim, a comparação mede o efeito de descartar
o histórico, tomando cuidado para manter o peso de ruído correto
em ambos os casos.

Para cada distância d=3, 5, 7 e 11, simulamos T=d rodadas. O ruído
por aresta assume 2%, 4% ou 6%. O ruído de cada medida intermediária
assume a mesma taxa ou o dobro dela. As duas decisões são avaliadas
sobre cada uma das mesmas 50 mil tentativas por condição.
O erro lógico é a diferença entre a paridade de costura prevista
e a paridade do total acumulado de erros físicos.

[Contagens em CSV](../dados/temporal.csv)

![As curvas comparam o decodificador temporal e o que observa apenas a última medida.](figuras/rodadas.png)

Em d=11, com 2% de erro nos dados e nas medidas, o erro lógico caiu
de 35.813 para 88 em 50.000 tentativas ao usar o histórico. Com 6% de
erro nos dados e 12% nas medidas, as contagens ficaram em 37.531 e
37.633, respectivamente. A diferença pareada nesse segundo caso
foi de 0,20 ponto percentual, com intervalo aproximado de 95% de
−0,33 a +0,74 ponto. Os dois métodos têm desempenho semelhante
nesse regime, com risco perto de 75%.

Esse ruído é fenomenológico. Cada rodada amostra falhas de dados
e medidas diretamente. O modelo não simula uma sequência de
portas, propagação durante a extração de síndrome ou erros
correlacionados. A medida final é perfeita por construção.
