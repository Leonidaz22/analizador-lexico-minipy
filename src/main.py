# ── main.py ────────────────────────────────────────────────────────────────
# Punto de entrada del analizador léxico de MiniPy.
#
# Uso:
#   python src/main.py <archivo.mpy> [opciones]
#
# Opciones:
#   -o, --salida ARCHIVO   guarda la salida en un archivo de texto (.txt)
#   -p, --posiciones       muestra línea:columna de cada token
#   -s, --sin-estructura   oculta NEWLINE, INDENT, DEDENT y EOF
#   -r, --resumen          agrega una tabla con el total de tokens por categoría
#   -c, --color            colorea la salida en la terminal
#
# Código de salida: 0 = sin errores léxicos, 1 = hay errores, 2 = error de uso.

import argparse
import sys
from collections import Counter

from lexer import Lexer
from tokens import TOKENS_ESTRUCTURA, TokenType

# Colores ANSI por categoría (solo con --color).
COLORES = {
    TokenType.KEYWORD: "\033[1;35m", TokenType.IDENTIFIER: "\033[36m",
    TokenType.NUMBER_INT: "\033[33m", TokenType.NUMBER_FLOAT: "\033[33m",
    TokenType.STRING: "\033[32m", TokenType.OPERATOR: "\033[1;37m",
    TokenType.DELIMITER: "\033[37m",
}
GRIS, ROJO, VERDE, NORMAL = "\033[90m", "\033[1;31m", "\033[1;32m", "\033[0m"


def leer_argumentos() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        prog="python src/main.py",
        description="Analizador léxico de MiniPy: convierte un programa en una lista de tokens.")
    p.add_argument("archivo", help="programa fuente de MiniPy (.mpy)")
    p.add_argument("-o", "--salida", metavar="ARCHIVO", help="guardar la salida en un .txt")
    p.add_argument("-p", "--posiciones", action="store_true", help="mostrar línea:columna")
    p.add_argument("-s", "--sin-estructura", action="store_true",
                   help="ocultar NEWLINE, INDENT, DEDENT y EOF")
    p.add_argument("-r", "--resumen", action="store_true", help="tabla de tokens por categoría")
    p.add_argument("-c", "--color", action="store_true", help="salida a color")
    return p.parse_args()


def formatear(lexer: Lexer, args: argparse.Namespace, color: bool) -> str:
    """Arma el reporte: lista de tokens, lista de errores y resumen."""
    pinta = (lambda codigo, texto: f"{codigo}{texto}{NORMAL}") if color else (lambda _c, t: t)
    salida = [f"Archivo: {args.archivo}", "", "Token List:"]

    visibles = [t for t in lexer.tokens
                if not (args.sin_estructura and t.type in TOKENS_ESTRUCTURA)]
    for i, tok in enumerate(visibles, start=1):
        texto = f"({pinta(COLORES.get(tok.type, GRIS), tok.type.name)}, {tok.valor_mostrado()})"
        linea = f"{i:>4}: {texto}"
        if args.posiciones:
            relleno = " " * max(1, 34 - len(f"{i:>4}: {tok}"))
            linea += relleno + pinta(GRIS, f"[{tok.line}:{tok.column}]")
        salida.append(linea)

    salida.append("")
    if lexer.errores:
        salida.append(pinta(ROJO, "Error List:"))
        for err in lexer.errores:
            salida.append(f"  {pinta(ROJO, str(err))}")
            salida.append(pinta(GRIS, err.señalar(lexer.lineas)))
    else:
        salida.append(pinta(VERDE, "No se encontraron errores léxicos."))

    if args.resumen:
        salida += ["", "Resumen por categoría:"]
        conteo = Counter(t.type for t in lexer.tokens)
        for tipo in TokenType:
            if conteo[tipo]:
                salida.append(f"  {tipo.name:<13}{conteo[tipo]:>5}")
        salida.append(f"  {'TOTAL':<13}{len(lexer.tokens):>5}")

    salida += ["", f"Tokens: {len(visibles)}   Errores léxicos: {len(lexer.errores)}"]
    return "\n".join(salida)


def main() -> int:
    args = leer_argumentos()
    try:
        with open(args.archivo, encoding="utf-8") as f:
            fuente = f.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"No se pudo leer '{args.archivo}': {e}", file=sys.stderr)
        return 2

    lexer = Lexer(fuente)
    lexer.analizar()

    print(formatear(lexer, args, color=args.color))
    if args.salida:  # el archivo .txt siempre se guarda sin colores
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(formatear(lexer, args, color=False) + "\n")
        print(f"\nSalida guardada en {args.salida}")
    return 1 if lexer.errores else 0


if __name__ == "__main__":
    sys.exit(main())
