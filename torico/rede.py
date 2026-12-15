"""Arestas e operadores binários sobre uma grade periódica quadrada."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Aresta:
    eixo: str
    linha: int
    coluna: int
    origem: int
    destino: int
    classe: int

    @property
    def sindrome(self) -> int:
        return (1 << self.origem) ^ (1 << self.destino)


class Toro:
    """Qubits nas arestas e testes de paridade X nos vértices."""

    def __init__(self, d: int):
        if type(d) is not int or d < 3:
            raise ValueError("A distância deve ser um inteiro a partir de 3.")
        self.d = d
        self.vertices = d * d
        self.qubits = 2 * self.vertices
        self.arestas = tuple(
            self._aresta(eixo, r, c)
            for eixo in ("h", "v")
            for r in range(d)
            for c in range(d)
        )
        self.ciclos = (
            sum(1 << self.indice("h", 0, c) for c in range(d)),
            sum(1 << self.indice("v", r, 0) for r in range(d)),
        )
        self.costuras = tuple(
            sum(1 << i for i, aresta in enumerate(self.arestas) if aresta.classe == classe)
            for classe in (1, 2)
        )

    def vertice(self, r: int, c: int) -> int:
        return (r % self.d) * self.d + c % self.d

    def indice(self, eixo: str, r: int, c: int) -> int:
        if eixo not in ("h", "v"):
            raise ValueError("O eixo deve ser h ou v.")
        base = self.vertices if eixo == "v" else 0
        return base + self.vertice(r, c)

    def _aresta(self, eixo: str, r: int, c: int) -> Aresta:
        origem = self.vertice(r, c)
        if eixo == "h":
            return Aresta(eixo, r, c, origem, self.vertice(r, c + 1), int(c == self.d - 1))
        return Aresta(eixo, r, c, origem, self.vertice(r + 1, c), 2 * int(r == self.d - 1))

    def plaqueta(self, r: int, c: int) -> int:
        """Borda do quadrado com canto superior esquerdo em (r,c)."""
        return (
            (1 << self.indice("h", r, c))
            ^ (1 << self.indice("v", r, c + 1))
            ^ (1 << self.indice("h", r + 1, c))
            ^ (1 << self.indice("v", r, c))
        )

    def medir(self, cadeia: int) -> tuple[int, int]:
        """Devolve a síndrome e as duas paridades, codificadas em um inteiro."""
        if not isinstance(cadeia, int) or cadeia < 0 or cadeia >= 1 << self.qubits:
            raise ValueError("Máscara de arestas inválida.")
        sindrome = 0
        classe = 0
        while cadeia:
            primeiro = cadeia & -cadeia
            aresta = self.arestas[primeiro.bit_length() - 1]
            sindrome ^= aresta.sindrome
            classe ^= aresta.classe
            cadeia ^= primeiro
        return sindrome, classe

    def residual(self, erro: int, correcao: int) -> tuple[int, int]:
        """Um residual fechado com classe diferente de zero é falha lógica."""
        return self.medir(erro ^ correcao)
