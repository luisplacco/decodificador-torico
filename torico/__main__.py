"""Inspeciona uma cadeia de erros ou calcula a posteriori das quatro classes."""

import argparse
import json

from .rede import Toro


def ler_cadeia(toro, arestas):
    erro = 0
    for especificacao in arestas:
        try:
            eixo, r, c = especificacao.split(":")
            linha, coluna = int(r), int(c)
            if not (0 <= linha < toro.d and 0 <= coluna < toro.d):
                raise ValueError
            bit = 1 << toro.indice(eixo, linha, coluna)
        except ValueError:
            raise ValueError(f"Aresta inválida: {especificacao!r}. Use h:r:c ou v:r:c.") from None
        erro ^= bit
    return erro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d", type=int, default=3)
    origem = parser.add_mutually_exclusive_group(required=True)
    origem.add_argument("--arestas", nargs="+", help="Exemplo: h:0:0 h:0:1")
    origem.add_argument("--sindrome", type=lambda texto: int(texto, 0),
                        help="Máscara binária, hexadecimal ou decimal.")
    parser.add_argument("--ph", type=float, default=0.10)
    parser.add_argument("--pv", type=float, default=0.10)
    args = parser.parse_args()
    try:
        if not 3 <= args.d <= 10:
            raise ValueError("Use uma distância entre 3 e 10.")
        from .transferencia import posterior

        toro = Toro(args.d)
        if args.arestas is not None:
            erro = ler_cadeia(toro, args.arestas)
            sindrome, classe_real = toro.medir(erro)
        else:
            sindrome, classe_real = args.sindrome, None
        previsao = posterior(toro, sindrome, args.ph, args.pv)
        melhor = max(range(4), key=previsao.probabilidades.__getitem__)
        print(json.dumps({
            "d": toro.d, "sindrome": hex(sindrome), "classe_real": classe_real,
            "classe_ml": melhor, "log_massa_sindrome": previsao.log_massa_sindrome,
            "posterior": dict(zip(["00", "H", "V", "H+V"], previsao.probabilidades, strict=True))
        }, ensure_ascii=False, indent=2))
    except ValueError as erro:
        parser.error(str(erro))


if __name__ == "__main__":
    main()
