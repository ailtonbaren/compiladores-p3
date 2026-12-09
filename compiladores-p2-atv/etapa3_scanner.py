"""Etapa 3 - scanner léxico para expressões e atribuições."""

from dataclasses import dataclass
import re
import sys


@dataclass(frozen=True)
class Token:
    lexema: str
    classe: str
    linha: int
    coluna: int

    def __str__(self) -> str:
        return f"<{self.lexema}, {self.classe}, {self.linha}, {self.coluna}>"


# A ordem é importante: palavras reservadas são reconhecidas antes de ID;
# números reais vêm antes de números inteiros.
TOKEN_PATTERNS = [
    ("NUM_REAL", re.compile(r"(?:\d+\.\d+|\.\d+)")),
    ("NUM_INT", re.compile(r"\d+")),
    ("ID", re.compile(r"[_A-Za-z][_A-Za-z0-9]*")),
    ("ATRIB", re.compile(r"=")),
    ("SOMA", re.compile(r"\+")),
    ("SUB", re.compile(r"-")),
    ("MULT", re.compile(r"\*")),
    ("DIV", re.compile(r"/")),
    ("ABRE_PAR", re.compile(r"\(")),
    ("FECHA_PAR", re.compile(r"\)")),
    ("PONTO_VIRG", re.compile(r";")),
]

RESERVADAS = {"var": "VAR", "imprimir": "IMPRIMIR"}


class ErroLexico(Exception):
    pass


def escanear(texto: str) -> list[Token]:
    tokens = []
    linha, coluna, pos = 1, 1, 0

    while pos < len(texto):
        caractere = texto[pos]

        if caractere in " \t\r":
            pos += 1
            coluna += 1
            continue
        if caractere == "\n":
            pos += 1
            linha += 1
            coluna = 1
            continue

        encontrado = False
        for classe, padrao in TOKEN_PATTERNS:
            match = padrao.match(texto, pos)
            if match:
                lexema = match.group(0)
                classe_real = RESERVADAS.get(lexema, classe)
                tokens.append(Token(lexema, classe_real, linha, coluna))
                pos = match.end()
                coluna += len(lexema)
                encontrado = True
                break

        if not encontrado:
            raise ErroLexico(
                f"símbolo desconhecido {caractere!r} na linha {linha}, coluna {coluna}"
            )

    return tokens


def main() -> None:
    if len(sys.argv) != 2:
        print("Uso: python etapa3_scanner.py entrada.txt", file=sys.stderr)
        raise SystemExit(2)

    caminho = sys.argv[1]
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            texto = arquivo.read()
        for token in escanear(texto):
            print(token)
    except OSError as erro:
        print(f"Erro ao abrir o arquivo: {erro}", file=sys.stderr)
        raise SystemExit(1)
    except ErroLexico as erro:
        print(f"ERRO LÉXICO: {erro}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
