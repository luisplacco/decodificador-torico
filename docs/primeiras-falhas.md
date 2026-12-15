# Quantas arestas já conseguem enganar o decodificador?

Considere distância ímpar d, ruído isotrópico e correção de peso mínimo.
Escreva E para o erro e C para a correção. Como E é uma cadeia
compatível com a síndrome, |C| ≤ |E|. Uma falha lógica exige que
E ⊕ C contenha um ciclo não contrátil, de comprimento pelo menos d.

Se |E| ≤ (d−1)/2, então |E ⊕ C| ≤ 2|E| < d. Nenhum erro desse peso
pode causar falha lógica.

O primeiro peso candidato é w = (d+1)/2. Agora |E ⊕ C| ≤ d+1.
Um ciclo que contorna o toro numa só direção tem comprimento ímpar,
porque o deslocamento de uma volta é ±d numa coordenada e zero na outra.
Enrolar em duas direções exige pelo menos 2d arestas. Assim, um residual
não trivial com até d+1 arestas precisa conter um ciclo de exatamente d
arestas. É uma linha reta fechada. Qualquer ciclo adicional precisaria
de mais que uma aresta.

Como E tem w arestas e o residual tem exatamente d = 2w−1, E e C não
podem se sobrepor. Se compartilhassem uma aresta, |E ⊕ C| seria no
máximo 2w−2. Logo, todos os erros de peso w que causam falha são
subconjuntos de uma linha reta fechada.

A recíproca vale. Para w erros sobre uma dessas linhas, o complemento
ao longo da linha tem peso w−1 e a mesma síndrome. Qualquer correção
mínima tem peso no máximo w−1. Sua diferença em relação ao complemento
pesa no máximo 2w−2, abaixo de d, portanto está na mesma classe lógica
que o complemento. O complemento junto com o erro é a linha inteira
em volta do toro.

Há d linhas horizontais e d verticais. Cada combinação com w arestas
de uma linha identifica essa linha, porque w ≥ 2. A contagem é

```text
peso mínimo de falha  w = (d+1)/2
casos nesse peso      2d × binomial(d, w)
```

Assim, para d ímpar fixo e p tendendo a zero, o risco lógico começa
em 2d × binomial(d,w) × pʷ. A aproximação pode ficar ruim mesmo em
taxas moderadas porque ignora todos os termos de pesos maiores.
Essa derivação usa ruído isotrópico e emparelhamento de peso mínimo.

O [CSV do censo](../dados/peso-minimo.csv) compara a fórmula com as
saídas do PyMatching para todos os erros até w nas grades d=3, 5 e 7.
A implementação envia as síndromes compactadas em bytes ao decodificador.

## Uma cota explícita em ruído baixo

Se há falha, a decomposição do residual em ciclos simples inclui um
ciclo não contrátil L de comprimento ℓ ≥ d. Dentro de L, toda aresta
pertence a E ou a C, e nunca aos dois. Trocar C por C ⊕ L preserva
a síndrome. Pela minimalidade da correção, C contém no máximo metade
das arestas de L. Portanto E contém pelo menos metade.

Para uma trajetória de ℓ arestas fixada de antemão, o limite de
Chernoff para ℓ ensaios Bernoulli de taxa p dá probabilidade de
ao menos metade dos erros limitada por (2√(p(1−p)))^ℓ. Há no máximo
d²·4·3^(ℓ−1) caminhos simples desse tamanho, contando com excesso
os pontos de partida e as orientações. Somar as probabilidades
desses eventos dá a cota

```text
P(falha) ≤ min(1, (4d²/3) · rᵈ/(1−r))       r = 6√(p(1−p)) < 1.
```

A cota tende a zero com d para p abaixo de aproximadamente 2,86%.
É uma garantia conservadora, obtida ao contar caminhos com excesso.
O [experimento clássico de Dennis e colaboradores](https://arxiv.org/abs/quant-ph/0110143)
analisa a transição com métodos mais finos.
