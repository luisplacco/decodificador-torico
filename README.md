# Decodificador tórico

Coloque dois erros consecutivos em uma linha de uma grade tórica de distância 3. A síndrome marca apenas as duas pontas. A correção mais curta usa uma única aresta pelo outro lado da costura. Todas as medições voltam ao normal, mas as três arestas juntas formam um ciclo em volta do toro. É uma falha lógica.

O projeto compara decodificadores para uma rodada de erros Z, com medições perfeitas. Os qubits ficam nas arestas. As duas paridades de travessia das costuras identificam o efeito sobre os dois qubits lógicos quando a cadeia residual fecha.

```powershell
python -m unittest discover -s tests -v
```

A geometria usa apenas a biblioteca padrão do Python.
