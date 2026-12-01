# ── rules.py ───────────────────────────────────────────────────────────────
# Reglas léxicas de MiniPy expresadas como expresiones regulares.
#
# Todas las reglas se unen en un solo patrón con grupos con nombre:
#     (?P<COMENTARIO>...)|(?P<CADENA>...)|...
# En cada posición, Python prueba las alternativas EN ORDEN y se queda con la
# primera que coincide. Por eso el orden importa:
#   * PALABRA va antes que los números para que "123abc" se detecte completo
#     como identificador inválido y no como 123 + abc.
#   * FLOTANTE va antes que ENTERO para que 3.14 no se parta en 3 . 14.
#   * Los operadores de dos caracteres (==, <=, **) van antes que los de uno.
#   * DESCONOCIDO (cualquier carácter) va al final: si nada más coincide,
#     el carácter no pertenece al lenguaje.

import re

from tokens import TokenType

# Identificador válido: letra ASCII o "_" seguida de letras, dígitos o "_".
ID_VALIDO = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# Operadores ordenados del más largo al más corto.
OPERADORES = ["**", "//", "==", "!=", "<=", ">=", "+=", "-=", "*=", "/=",
              "+", "-", "*", "/", "%", "=", "<", ">"]
DELIMITADORES = ["(", ")", "[", "]", ":", ",", ";"]

# (nombre, expresión regular, acción)
#   acción = TokenType  -> se genera un token de esa categoría
#   acción = None       -> se descarta (espacios, comentarios)
#   acción = "PALABRA"  -> el lexer decide si es KEYWORD, IDENTIFIER o error
#   acción = "LEXnn"    -> se reporta el error léxico con ese código
REGLAS: list[tuple[str, str, object]] = [
    ("ESPACIO",       r"[ \t]+",                                   None),
    ("COMENTARIO",    r"\#[^\n]*",                                 None),
    ("CADENA",        r'"(?:[^"\\\n]|\\.)*"' r"|'(?:[^'\\\n]|\\.)*'",
                                                                   TokenType.STRING),
    ("CADENA_ABIERTA", r"[\"'][^\n]*",                             "LEX06"),
    # Secuencia de letras/dígitos/_ (incluye letras con acento y símbolos
    # pegados como $ @ ?) que contiene al menos una letra o "_".
    ("PALABRA",       r"[\w$@?]*[^\W\d][\w$@?]*",                  "PALABRA"),
    ("FLOTANTE_SUFIJO", r"\d+\.\d+[\w$@?]*[^\W\d][\w$@?]*",        "LEX04"),
    ("FLOTANTE",      r"\d+\.\d+",                                 TokenType.NUMBER_FLOAT),
    ("FLOTANTE_INC",  r"\d+\.(?!\d)|\.\d+",                        "LEX04"),
    ("CEROS_IZQ",     r"0\d+",                                     "LEX05"),
    ("ENTERO",        r"\d+",                                      TokenType.NUMBER_INT),
    ("OPERADOR",      "|".join(re.escape(o) for o in OPERADORES),  TokenType.OPERATOR),
    ("DELIMITADOR",   "|".join(re.escape(d) for d in DELIMITADORES), TokenType.DELIMITER),
    ("DESCONOCIDO",   r".",                                        "LEX01"),
]

PATRON = re.compile("|".join(f"(?P<{nombre}>{regex})" for nombre, regex, _ in REGLAS))
ACCIONES = {nombre: accion for nombre, _, accion in REGLAS}
