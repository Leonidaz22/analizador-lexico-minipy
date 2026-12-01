# ── lexer.py ───────────────────────────────────────────────────────────────
# Analizador léxico de MiniPy (implementación manual con expresiones regulares).
#
# Recibe el texto fuente y produce:
#   * una lista ordenada de Token
#   * una lista de LexError
# Cuando encuentra un error NO se detiene: lo registra, se salta el lexema
# erróneo y continúa, de modo que un solo análisis reporta todos los errores.
#
# Funcionamiento general, línea por línea:
#   1. Si la línea está vacía o solo tiene un comentario, se ignora.
#   2. Se mide la sangría y se generan INDENT / DEDENT (bloques estilo Python).
#   3. Se recorre el resto de la línea con el patrón de rules.py.
#   4. Se agrega NEWLINE al terminar la línea lógica. Si hay un paréntesis o
#      corchete abierto, la línea continúa en la siguiente (como en Python).

from errors import LexError, mensaje
from rules import ACCIONES, ID_VALIDO, PATRON
from tokens import KEYWORDS, Token, TokenType

ANCHO_SANGRIA = 4  # cada nivel de bloque son 4 espacios


class Lexer:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.lineas = fuente.splitlines()
        self.tokens: list[Token] = []
        self.errores: list[LexError] = []
        self._niveles = [0]       # pila de niveles de sangría abiertos
        self._abiertos = []       # pila de ( y [ abiertos: (línea, columna, símbolo)

    # ── API pública ───────────────────────────────────────────────────────
    def analizar(self) -> tuple[list[Token], list[LexError]]:
        """Tokeniza todo el archivo y devuelve (tokens, errores)."""
        num = 0
        for num, texto in enumerate(self.lineas, start=1):
            if self._abiertos:
                # Continuación de una expresión entre paréntesis: la sangría
                # de esta línea no importa.
                self._tokenizar_linea(texto, num, 0)
            else:
                sin_sangria = texto.lstrip(" \t")
                if sin_sangria == "" or sin_sangria.startswith("#"):
                    continue  # línea en blanco o solo comentario
                inicio = len(texto) - len(sin_sangria)
                self._procesar_sangria(texto[:inicio], num)
                self._tokenizar_linea(texto, num, inicio)
            if not self._abiertos:
                self._agregar(TokenType.NEWLINE, "\n", num, len(texto) + 1)

        if self._abiertos:
            linea, col, simbolo = self._abiertos[0]
            self._error(linea, col, "LEX10",
                        mensaje("LEX10", f"'{simbolo}' de la línea {linea} nunca se cerró"))
            self._agregar(TokenType.NEWLINE, "\n", num, len(self.lineas[-1]) + 1)

        # Al final del archivo se cierran todos los bloques abiertos.
        fin = num + 1
        while len(self._niveles) > 1:
            self._niveles.pop()
            self._agregar(TokenType.DEDENT, str(self._niveles[-1]), fin, 1)
        self._agregar(TokenType.EOF, "", fin, 1)
        return self.tokens, self.errores

    # ── Sangría ───────────────────────────────────────────────────────────
    def _procesar_sangria(self, prefijo: str, num: int) -> None:
        """Compara la sangría de la línea con la pila y genera INDENT/DEDENT."""
        if "\t" in prefijo:
            self._error(num, prefijo.index("\t") + 1, "LEX07",
                        mensaje("LEX07", "use espacios para sangrar, no tabuladores"))
        ancho = len(prefijo.replace("\t", " " * ANCHO_SANGRIA))
        multiplo = ancho % ANCHO_SANGRIA == 0
        if not multiplo:
            self._error(num, 1, "LEX08",
                        mensaje("LEX08", f"la línea tiene {ancho} espacios"), length=ancho)

        if ancho > self._niveles[-1]:
            self._niveles.append(ancho)
            self._agregar(TokenType.INDENT, str(ancho), num, 1)
            return
        while ancho < self._niveles[-1]:
            self._niveles.pop()
            self._agregar(TokenType.DEDENT, str(self._niveles[-1]), num, 1)
        if ancho != self._niveles[-1] and multiplo:
            self._error(num, 1, "LEX09",
                        mensaje("LEX09", f"{ancho} espacios no coincide con ningún bloque "
                                         f"anterior (se esperaba {self._niveles[-1]})"),
                        length=ancho)

    # ── Tokens de una línea ───────────────────────────────────────────────
    def _tokenizar_linea(self, texto: str, num: int, inicio: int) -> None:
        for m in PATRON.finditer(texto, inicio):
            regla, lexema = m.lastgroup, m.group()
            col = m.start() + 1
            accion = ACCIONES[regla]

            if accion is None:                       # espacio o comentario
                continue
            if accion == "PALABRA":
                self._clasificar_palabra(lexema, num, col)
            elif isinstance(accion, TokenType):
                self._agregar(accion, lexema, num, col)
                if accion is TokenType.DELIMITER:
                    self._balancear(lexema, num, col)
            else:                                    # código de error LEXnn
                self._error(num, col, accion, self._describir(accion, lexema),
                            length=len(lexema))

    def _clasificar_palabra(self, lexema: str, num: int, col: int) -> None:
        """Decide si una palabra es KEYWORD, IDENTIFIER o un identificador inválido."""
        if ID_VALIDO.fullmatch(lexema):
            tipo = TokenType.KEYWORD if lexema in KEYWORDS else TokenType.IDENTIFIER
            self._agregar(tipo, lexema, num, col)
        elif lexema[0].isdigit():
            self._error(num, col, "LEX02",
                        mensaje("LEX02", f"'{lexema}' no puede comenzar con un dígito"),
                        len(lexema))
        else:
            malo = next(c for c in lexema if not (c.isascii() and (c.isalnum() or c == "_")))
            donde = "comenzar con" if lexema[0] == malo else "contener"
            self._error(num, col, "LEX03",
                        mensaje("LEX03", f"'{lexema}' no puede {donde} el carácter '{malo}'"),
                        len(lexema))

    def _balancear(self, simbolo: str, num: int, col: int) -> None:
        """Lleva la cuenta de ( [ abiertos para saber si la línea continúa."""
        if simbolo in "([":
            self._abiertos.append((num, col, simbolo))
        elif simbolo in ")]" and self._abiertos:
            # Si los paréntesis no corresponden, es un error sintáctico,
            # no léxico: aquí solo importa cuántos siguen abiertos.
            self._abiertos.pop()

    # ── Utilidades ────────────────────────────────────────────────────────
    @staticmethod
    def _describir(codigo: str, lexema: str) -> str:
        if codigo == "LEX01":
            return mensaje(codigo, f"'{lexema}' no pertenece al lenguaje")
        if codigo == "LEX04":
            if lexema.startswith("."):
                return mensaje(codigo, f"'{lexema}' necesita dígitos antes del punto (0{lexema})")
            if lexema.endswith("."):
                return mensaje(codigo, f"'{lexema}' necesita dígitos después del punto ({lexema}0)")
            return mensaje(codigo, f"'{lexema}' tiene letras pegadas al número")
        if codigo == "LEX05":
            return mensaje(codigo, f"'{lexema}' (escriba {int(lexema)})")
        if codigo == "LEX06":
            return mensaje(codigo, f"falta la comilla {lexema[0]} de cierre")
        return mensaje(codigo, f"'{lexema}'")

    def _agregar(self, tipo: TokenType, valor: str, linea: int, columna: int) -> None:
        self.tokens.append(Token(tipo, valor, linea, columna))

    def _error(self, linea: int, columna: int, codigo: str, texto: str, length: int = 1) -> None:
        self.errores.append(LexError(linea, columna, codigo, texto, length))


def tokenizar(fuente: str) -> tuple[list[Token], list[LexError]]:
    """Atajo: tokenizar(texto) -> (tokens, errores)."""
    return Lexer(fuente).analizar()
