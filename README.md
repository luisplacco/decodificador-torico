# Decodificador tórico

[**Abrir o simulador**](https://luisplacco.github.io/decodificador-torico/) · [Baixar HTML offline](https://github.com/luisplacco/decodificador-torico/releases/latest/download/torico.html) · [Método e referências](docs/metodo.md)

Coloque dois erros consecutivos em uma linha de uma grade tórica de distância 3. A síndrome marca apenas as duas pontas. A correção mais curta usa uma única aresta pelo outro lado da costura. Todas as medições voltam ao normal, mas as três arestas juntas formam um ciclo em volta do toro. É uma falha lógica.

Na grade interativa, use **Caminho pela costura** para montar o primeiro caso.
Em **Quando a classe vence**, compare a cadeia mais provável com a classe mais
provável. A primeira tem três arestas. A segunda só tem cadeias de quatro ou
mais arestas, mas ganha ao somar suas probabilidades.
Use **Projeção 3D** para seguir o ciclo na superfície do toro.

## O que a varredura mostrou

Em **27,9 milhões de tentativas** com medidas perfeitas, aumentar a distância
de 17 para 31 reduziu o risco lógico de 21,94% para 20,50% com 10% de erro por
aresta. Com 10,6% de erro, ele subiu de 29,29% para 31,54%. Os ajustes com
diferentes recortes mostram a transição perto de 10,3% e a sensibilidade às
correções de tamanho finito. [Resultados](docs/resultados.md) ·
[Ajustes e incerteza](docs/escalonamento.md)

## O que está implementado

- Enumeração de **262.144 padrões de erro** em d=3. O CSV mede o risco lógico exato da classe mais provável e do emparelhamento. [Comparação exata](dados/exato-d3.csv)
- Enumeração de **67.108.864 cadeias** para uma síndrome de 50 qubits, separadas nas quatro classes. [Caso d=5](dados/caso-d5.json)
- Contração por transferência entre linhas para obter as probabilidades das classes em grades de até d=10, sem percorrer todos os produtos de plaquetas.
- Emparelhamento por peso mínimo em grades de distância até 31, com ruído diferente por direção e comparação sobre as mesmas amostras. [Dados e comandos](dados/README.md) · [Plano da varredura](experimentos/plano.json)
- Dedução da quantidade de erros na primeira ordem que pode causar falha e comparação com o censo de todos esses padrões até d=7. [Contagem dos ciclos retos](docs/primeiras-falhas.md)
- Um segundo experimento com medidas ruidosas usa um grafo no espaço-tempo e compara o histórico inteiro com a última medida perfeita. [Resultados das rodadas repetidas](docs/rodadas.md)
- Dois estudos de redução de variância, um pela soma condicional das classes e outro por uma proposta que inclina ciclos lógicos. [Ganho da classe](docs/ganho-da-classe.md) · [Eventos raros](docs/eventos-raros.md)

O estudo principal usa uma rodada de erros Z independentes e medições perfeitas.
Os qubits ficam nas arestas. As paridades de travessia das costuras
identificam o efeito sobre os dois bits lógicos quando a cadeia residual fecha.

## Reproduzir

Use Python 3.14 para as versões fixadas das dependências e Node.js 22 ou
superior para empacotar o simulador. O HTML pronto funciona sozinho.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m torico --d 3 --sindrome 0xee
.\.venv\Scripts\python.exe -m experimentos.exatos
node --test web/toro.test.mjs
node web/build.mjs
```

Os comandos `python -m experimentos.temporal` e `python -m experimentos.figuras`
reproduzem a comparação de várias rodadas e as figuras estáticas.

Abra `dist/torico.html` ou execute `ABRIR SIMULADOR.bat`.

Para rodar ou retomar a varredura, use o mesmo caminho do banco e o mesmo
plano. O CSV só inclui condições com todos os lotes daquele estágio
concluídos.

```powershell
.\.venv\Scripts\python.exe -m experimentos.painel experimentos/plano.json --db work/torico-v1.sqlite
.\.venv\Scripts\python.exe -m experimentos.painel experimentos/plano.json --db work/torico-v1.sqlite --estado
```

## Referências de interface

A edição de arestas e a leitura separada de síndrome, correção e ciclo
residual seguem o uso de grades interativas para estudar a correção
quântica de erros. A visualização periódica foi feita para este modelo.
[QEC Explorer](https://github.com/kondshk/QEC-Explorer) ·
[Keeping a Qubit Alive](https://qcompiler.jaspersands.com/)
