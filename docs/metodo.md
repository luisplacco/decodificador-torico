# Métrica de erro lógico

## Grade periódica

Há d² vértices e 2d² arestas. Cada qubit ocupa uma aresta da grade. Uma aresta
horizontal H(r,c) liga (r,c) a (r,c+1). Uma vertical V(r,c) liga (r,c) a
(r+1,c). Os índices são módulo d. A lista de bits começa pelas horizontais
em ordem de linha e coluna, seguida das verticais na mesma ordem.

O erro é uma cadeia de operadores Z. Um vértice muda de sinal quando recebe
um número ímpar de arestas com erro. Esse mapa é a fronteira da cadeia,
implementada com XOR. A paridade total da síndrome é sempre par.

Um produto de plaquetas vizinhas pode mudar a forma de um ciclo fechado sem
afetar a informação. Dois ciclos que contornam o toro geram as duas classes
lógicas independentes. Para distingui-las, contamos a paridade nas costuras
H(r,d−1) e V(d−1,c). As plaquetas cruzam cada costura zero ou duas vezes.
Quando erro e correção têm a mesma síndrome, sua diferença por XOR é
fechada. Se essa diferença cruza uma costura um número ímpar de vezes, há
falha lógica. As paridades de uma cadeia aberta são rótulos relativos.
Comparamos essas paridades entre cadeias com a mesma síndrome.

## Duas perguntas para o decodificador

- **Cadeia mais provável.** Encontre uma combinação compatível com a
  síndrome com custo total mínimo. Cada aresta de probabilidade p tem
  custo ln((1−p)/p). Para ruído isotrópico, isso equivale a minimizar o
  número de arestas. Em grades grandes, usamos o emparelhamento de
  peso mínimo (MWPM) do PyMatching. Rodamos com pesos calibrados e pesos
  iguais sobre as mesmas amostras quando p horizontal difere do vertical.
- **Classe mais provável.** Some as probabilidades de todas as cadeias de
  uma classe compatíveis com a síndrome. Uma classe pode conter muitas
  cadeias relativamente prováveis e ganhar de outra que contém a cadeia
  individual mais provável. Uma distância igual no emparelhamento também
  pode deixar mais de uma classe candidata.

Em d=3, a enumeração percorre as 262.144 máscaras em ordem Gray,
mudando uma aresta por passo. A tabela guarda contagens inteiras por
síndrome, classe de costura, peso horizontal e peso vertical. Depois
avaliamos o polinômio com as probabilidades de cada orientação. Cada
uma das 256 síndromes possíveis tem 1.024 máscaras, com 256 por
classe.

Para uma síndrome fixa, d até 5, usamos outro enumerador. Primeiro
construímos um representante com uma árvore que evita as costuras.
Depois somamos as quatro combinações de ciclos lógicos e todas as
combinações de d²−1 bordas de plaqueta independentes. As quatro classes
têm 2^(d²−1) cadeias cada. O teste cruza os dois algoritmos em todas as
síndromes possíveis de d=3. Em d=5, a inspeção de uma síndrome percorre
67.108.864 cadeias sem manter todas na memória.

O risco exato de cada decodificador em d=3 é a soma da massa das
classes que ele não escolheria. O CSV distingue a implementação
PyMatching do desempate por menor rótulo de classe. São convenções
diferentes quando há empate de custo entre classes. A tabela de
contagens é exata, e a avaliação das probabilidades usa ponto flutuante.

## Transferência por linhas

Para obter a probabilidade de uma classe em grades maiores, introduzimos
um bit de seleção para cada plaqueta. Uma aresta pertence à cadeia
resultante se o bit da cadeia de referência somado aos dois bits de suas
plaquetas vizinhas for ímpar. Fixamos a cadeia de referência para uma
das quatro classes e somamos sobre os bits das plaquetas.

Para um estado de linha a, de d bits, os pesos das arestas verticais
dependem apenas dos pares vizinhos dentro de a. Eles dão um fator
diagonal Vᵣ. Os pesos horizontais ligam dois estados de linha a e b.
Como cada coluna contribui separadamente, a matriz Kᵣ é o produto de
Kronecker de d matrizes 2×2. O índice r percorre as linhas da grade.

```text
massa(classe) = tr(K₀ V₀ K₁ V₁ … K₍d−1₎ V₍d−1₎) / 2
```

O traço fecha a fronteira periódica. Dividimos por dois porque inverter
todos os bits de plaqueta preserva a cadeia. O código aplica cada fator
2×2 aos pares de colunas apropriados sem construir Kᵣ. A contração
consome O(d²4ᵈ) operações e O(4ᵈ) memória. Reescalamos a matriz a cada
linha e acumulamos os logaritmos das escalas. Uma referência pedagógica
como essa é útil entre d=3 e d=10, para uma síndrome por vez, em taxas
de pelo menos uma parte por milhão. Ela confere com a enumeração
independente para d=3 e d=4. O método de Bravyi, Suchara e Vargo é
outra abordagem à decodificação por máxima verossimilhança.

## Varredura por amostragem

Em cada tentativa os erros de cada aresta são independentes, com
probabilidade conforme a orientação. Uma condição fixa a distância
e o par de probabilidades. Medimos falha em qualquer um dos dois bits
lógicos. Queremos comparar tendências entre distâncias, e não estimar
com precisão um limiar assintótico a partir de uma interseção de duas
curvas finitas.

Os intervalos de Wilson de 95% no CSV são pontuais. No estudo de
orientação, as duas decisões são feitas sobre as mesmas tentativas.
As colunas distinguem falhas de ambos, só do calibrado e só do que
usa pesos iguais. Essas contagens permitem uma comparação pareada.
O piloto reutiliza os dois primeiros lotes de cada condição maior,
portanto os dois conjuntos não são amostras independentes.

Cada lote usa uma chave de semente que inclui distância, taxas,
tamanho e índice. O SQLite registra o lote concluído numa transação.
Interromper e retomar com o mesmo plano e versões preserva os
resultados. Este é um modelo com um único tipo de erro de Pauli,
uma rodada e síndrome perfeita. Ele não inclui erros de porta,
perda de medição ou decodificação no espaço-tempo.

## Referências

- [Dennis, Kitaev, Landahl e Preskill, *Topological quantum memory*](https://arxiv.org/abs/quant-ph/0110143).
- [Bravyi, Suchara e Vargo, *Efficient algorithms for maximum likelihood decoding in the surface code*](https://doi.org/10.1103/PhysRevA.90.032326).
- [Higgott e Gidney, *Sparse Blossom*](https://arxiv.org/abs/2303.15933).
- [PyMatching, documentação da matriz de observáveis e decodificação em lotes](https://pymatching.readthedocs.io/en/stable/api.html).
