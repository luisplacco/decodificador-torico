# Medir falhas raras inclinando ciclos lógicos

É fácil obter uma tabela de zeros quando o código grande funciona
bem. Se nenhuma das n tentativas aleatórias falhar, isso só informa
que o risco pode ser pequeno diante de n. Para procurar melhor as
falhas, partimos dos ciclos retos identificados na [contagem de
peso mínimo](primeiras-falhas.md).

## Distribuição de proposta

No modelo-alvo P, cada aresta falha com probabilidade p. A proposta
Q é uma mistura. Com probabilidade 1−α, gere um erro pelo próprio P.
Com probabilidade α, escolha uniformemente uma das 2d linhas
horizontais ou verticais que dão uma volta no toro. Nessa linha use
probabilidade q > p. No restante da rede mantenha p. O decodificador
continua usando os pesos do modelo-alvo.

Se kℓ é a quantidade de erros na linha ℓ, a razão de massas é

```text
Q(E) / P(E) = (1−α) + α/(2d) Σℓ (q/p)^kℓ ((1−q)/(1−p))^(d−kℓ).
```

A soma passa por todas as linhas, inclusive as que não foram
sorteadas. O mesmo padrão E poderia vir de vários componentes da
mistura. O peso é P(E)/Q(E), limitado por 1/(1−α). Cada amostra
contribui com peso vezes o indicador de falha lógica. Sua esperança
sob Q é o risco sob P, porque Q(E) cancela no somatório.

## Diagnósticos

Usamos α=0,85 e q=45% nas condições publicadas. A coluna
`falhas_na_proposta` é um contador sob Q. O risco ponderado
em `risco` é a estimativa sob P. A média dos pesos deve tender
a um. O tamanho efetivo global dos pesos ajuda a diagnosticar
concentração. A quantidade que interessa para o risco é o
erro padrão das contribuições ponderadas, que pode continuar
alto mesmo com muitos eventos sob Q.

Se o estimador direto observar zero falhas, sua variância
empírica também fica zero. Isso não é uma medida da precisão
do resultado. Se quiser um limite unilateral de 95% para esse
caso, use 1−0,05^(1/n). A proposta privilegia ciclos retos e
pode deixar subamostrados outros tipos de erro. Não tratamos
a redução de variância como garantida para toda taxa ou distância.

O teste da mistura soma as probabilidades em todos os 262.144
padrões de d=3. Outro teste confere duas marginais ponderadas
por orientação em d=5.

Em d=31 com p=5,5%, a simulação direta encontrou três falhas
em 100.000 tentativas. A proposta inclinada encontrou 26.258
falhas em seu próprio conjunto, mas o erro padrão ponderado
ficou maior que o da simulação direta. Em p=4,5%, a proposta
produziu uma estimativa pequena onde a simulação direta tinha
zero falhas. O erro padrão ainda foi cerca de metade do valor
estimado. A frequência de falhas sob Q não mede a precisão da
estimativa sob P.

[Resultados em CSV](../dados/raros.csv) · [Hesterberg, misturas defensivas](https://www.stat.cmu.edu/technometrics/90-00/vol-37-02/v3702185.pdf)
