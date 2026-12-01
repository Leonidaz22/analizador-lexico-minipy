# ── tokens.py ──────────────────────────────────────────────────────────────
# Define las categorías de token que reconoce MiniPy, el conjunto de palabras
# reservadas y la clase Token. Está separado del lexer para que cualquier fase
# posterior (por ejemplo, un parser) comparta exactamente las mismas definiciones.

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """Categorías de token del lenguaje MiniPy."""

    # Literales e identificadores
    KEYWORD = auto()       # palabra reservada: if, while, print...
    IDENTIFIER = auto()    # nombre de variable o función: x, total, mi_var
    NUMBER_INT = auto()    # entero: 0, 42, 1024
    NUMBER_FLOAT = auto()  # flotante: 3.14, 0.5
    STRING = auto()        # cadena: "hola", 'adiós'

    # Símbolos
    OPERATOR = auto()      # + - * / // % ** = == != < > <= >= += -= *= /=
    DELIMITER = auto()     # ( ) [ ] : , ;

    # Estructura (MiniPy usa sangría en lugar de llaves, como Python)
    NEWLINE = auto()       # fin de una línea lógica
    INDENT = auto()        # aumenta el nivel de sangría (abre bloque)
    DEDENT = auto()        # disminuye el nivel de sangría (cierra bloque)

    EOF = auto()           # fin de archivo


# Palabras reservadas: tienen la forma de un identificador, pero el lexer las
# reclasifica como KEYWORD y no pueden usarse como nombres de variable.
KEYWORDS: frozenset[str] = frozenset({
    "if", "elif", "else", "while", "def", "return", "print",
    "and", "or", "not", "True", "False", "break", "continue", "pass",
})

# Categorías que solo describen la estructura del programa (no aparecen escritas
# en el código fuente). main.py permite ocultarlas con --sin-estructura.
TOKENS_ESTRUCTURA = frozenset({
    TokenType.NEWLINE, TokenType.INDENT, TokenType.DEDENT, TokenType.EOF,
})


@dataclass
class Token:
    """Unidad léxica reconocida, con su posición en el código fuente."""

    type: TokenType
    value: str
    line: int     # línea (desde 1)
    column: int   # columna (desde 1)

    def valor_mostrado(self) -> str:
        """Valor entre comillas, como en la especificación: (KEYWORD, "if")."""
        valor = self.value.replace("\n", "\\n")
        if '"' in valor:                      # p. ej. la cadena "hola"
            return f"'{valor}'"
        return f'"{valor}"'

    def __str__(self) -> str:
        return f"({self.type.name}, {self.valor_mostrado()})"
