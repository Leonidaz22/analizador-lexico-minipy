# ── errors.py ──────────────────────────────────────────────────────────────
# Catálogo de errores léxicos de MiniPy y su formato de reporte.
# Cada error guarda línea, columna, código y una descripción clara; además puede
# mostrar la línea del código fuente con una flecha (^) bajo el problema.

from dataclasses import dataclass

# Código -> título del error. La descripción concreta la arma el lexer.
CATALOGO = {
    "LEX01": "Símbolo desconocido",
    "LEX02": "Identificador inválido",
    "LEX03": "Identificador inválido",
    "LEX04": "Número flotante mal formado",
    "LEX05": "Entero con ceros a la izquierda",
    "LEX06": "Cadena sin cerrar",
    "LEX07": "Tabulador en la sangría",
    "LEX08": "Sangría que no es múltiplo de 4",
    "LEX09": "Sangría inconsistente",
    "LEX10": "Fin de archivo con paréntesis abierto",
}


@dataclass
class LexError:
    """Error léxico con su ubicación exacta."""

    line: int
    column: int
    code: str        # LEX01 ... LEX10
    message: str     # descripción del problema
    length: int = 1  # caracteres que abarca (para subrayar con ^^^)

    def __str__(self) -> str:
        return f"Línea {self.line}, Columna {self.column}: [{self.code}] {self.message}"

    def señalar(self, lineas_fuente: list[str]) -> str:
        """Devuelve la línea del código con ^ debajo de la parte errónea."""
        if not 1 <= self.line <= len(lineas_fuente):
            return ""
        texto = lineas_fuente[self.line - 1].replace("\t", " ")
        margen = f"{self.line:>5} | "
        flecha = " " * (self.column - 1) + "^" * max(1, self.length)
        return f"{margen}{texto}\n{' ' * (len(margen) - 2)}| {flecha}"


def mensaje(code: str, detalle: str) -> str:
    """Une el título del catálogo con el detalle del caso concreto."""
    return f"{CATALOGO[code]}: {detalle}"
