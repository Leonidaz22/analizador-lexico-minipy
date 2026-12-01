# ── test_lexer.py ──────────────────────────────────────────────────────────
# Pruebas automáticas del analizador léxico de MiniPy.
# Uso (desde la raíz del repositorio):
#     python -m unittest discover -s tests -v

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "src"))

from lexer import tokenizar          # noqa: E402
from tokens import TokenType as T    # noqa: E402

ESTRUCTURA = {T.NEWLINE, T.INDENT, T.DEDENT, T.EOF}


def pares(codigo):
    """Tokens como pares (tipo, valor), sin los de estructura."""
    tokens, _ = tokenizar(codigo)
    return [(t.type, t.value) for t in tokens if t.type not in ESTRUCTURA]


def codigos(codigo):
    """Códigos de error con su línea y columna."""
    _, errores = tokenizar(codigo)
    return [(e.code, e.line, e.column) for e in errores]


class TokensValidos(unittest.TestCase):
    def test_palabras_reservadas_vs_identificadores(self):
        self.assertEqual(pares("if ifx else _x variable1 while True"), [
            (T.KEYWORD, "if"), (T.IDENTIFIER, "ifx"), (T.KEYWORD, "else"),
            (T.IDENTIFIER, "_x"), (T.IDENTIFIER, "variable1"),
            (T.KEYWORD, "while"), (T.KEYWORD, "True")])

    def test_numeros(self):
        self.assertEqual(pares("0 42 3.14 0.5"), [
            (T.NUMBER_INT, "0"), (T.NUMBER_INT, "42"),
            (T.NUMBER_FLOAT, "3.14"), (T.NUMBER_FLOAT, "0.5")])

    def test_operadores_largos_antes_que_cortos(self):
        valores = [v for _, v in pares("a ** b // c == d != e <= f >= g += h -= i")]
        for op in ["**", "//", "==", "!=", "<=", ">=", "+=", "-="]:
            self.assertIn(op, valores)

    def test_delimitadores(self):
        self.assertEqual([v for _, v in pares("( ) [ ] : , ;")],
                         ["(", ")", "[", "]", ":", ",", ";"])

    def test_cadenas_y_comentarios(self):
        self.assertEqual(pares('print("hola # no es comentario", \'a\\\'b\')  # sí'), [
            (T.KEYWORD, "print"), (T.DELIMITER, "("),
            (T.STRING, '"hola # no es comentario"'), (T.DELIMITER, ","),
            (T.STRING, "'a\\'b'"), (T.DELIMITER, ")")])

    def test_ejemplo_de_la_especificacion(self):
        tipos = [t for t, _ in pares("if x > 10 then\n    y = x * 2;\n")]
        self.assertEqual(tipos[:4], [T.KEYWORD, T.IDENTIFIER, T.OPERATOR, T.NUMBER_INT])
        self.assertEqual(tipos[-1], T.DELIMITER)

    def test_posicion(self):
        tokens, _ = tokenizar("x = 1\n  \nif x:\n    y = 2")
        y = next(t for t in tokens if t.value == "y")
        self.assertEqual((y.line, y.column), (4, 5))


class Sangria(unittest.TestCase):
    def test_indent_dedent_balanceados(self):
        tokens, errores = tokenizar("if a:\n    if b:\n        x = 1\ny = 2\n")
        tipos = [t.type for t in tokens]
        self.assertEqual(errores, [])
        self.assertEqual(tipos.count(T.INDENT), 2)
        self.assertEqual(tipos.count(T.DEDENT), 2)
        self.assertEqual(tipos[-1], T.EOF)

    def test_lineas_vacias_y_comentarios_no_cambian_bloque(self):
        tokens, errores = tokenizar("if a:\n\n# comentario\n    x = 1\n")
        self.assertEqual(errores, [])
        self.assertEqual([t.type for t in tokens].count(T.INDENT), 1)

    def test_parentesis_continua_linea(self):
        tokens, errores = tokenizar("v = [1,\n  2]\n")
        self.assertEqual(errores, [])
        self.assertEqual([t.type for t in tokens].count(T.NEWLINE), 1)

    def test_errores_de_sangria(self):
        self.assertEqual(codigos("if a:\n\tx = 1\n"), [("LEX07", 2, 1)])
        self.assertEqual(codigos("if a:\n   x = 1\n"), [("LEX08", 2, 1)])
        self.assertEqual(codigos("if a:\n        x = 1\n    y = 2\n"), [("LEX09", 3, 1)])
        self.assertEqual(codigos("v = (1,\n2\n"), [("LEX10", 1, 5)])


class ErroresLexicos(unittest.TestCase):
    def test_simbolos_desconocidos(self):
        self.assertEqual(codigos("x = 10 $ 2\ny = x ? 3"),
                         [("LEX01", 1, 8), ("LEX01", 2, 7)])

    def test_identificadores_invalidos(self):
        self.assertEqual(codigos("123abc = 5"), [("LEX02", 1, 1)])
        self.assertEqual(codigos("@var = 1"), [("LEX03", 1, 1)])
        self.assertEqual(codigos("x = año"), [("LEX03", 1, 5)])
        self.assertEqual(codigos("precio$ = 1"), [("LEX03", 1, 1)])

    def test_numeros_mal_formados(self):
        self.assertEqual(codigos("a = 3."), [("LEX04", 1, 5)])
        self.assertEqual(codigos("a = .5"), [("LEX04", 1, 5)])
        self.assertEqual(codigos("a = 2.5kg"), [("LEX04", 1, 5)])
        self.assertEqual(codigos("a = 007"), [("LEX05", 1, 5)])

    def test_cadena_sin_cerrar(self):
        self.assertEqual(codigos('m = "hola'), [("LEX06", 1, 5)])

    def test_continua_despues_de_un_error(self):
        tokens, errores = tokenizar("x = $ 1\ny = 2")
        self.assertEqual(len(errores), 1)
        self.assertIn((T.IDENTIFIER, "y"), [(t.type, t.value) for t in tokens])

    def test_mensaje_con_linea_y_columna(self):
        _, errores = tokenizar("x = 10 $ 2")
        self.assertTrue(str(errores[0]).startswith("Línea 1, Columna 8: [LEX01]"))


class ArchivosDePrueba(unittest.TestCase):
    def _carpeta(self, nombre):
        ruta = os.path.join(RAIZ, "tests", nombre)
        return [os.path.join(ruta, f) for f in sorted(os.listdir(ruta)) if f.endswith(".mpy")]

    def test_programas_validos_sin_errores(self):
        for ruta in self._carpeta("valid"):
            with self.subTest(archivo=os.path.basename(ruta)):
                with open(ruta, encoding="utf-8") as f:
                    _, errores = tokenizar(f.read())
                self.assertEqual(errores, [])

    def test_programas_invalidos_con_errores(self):
        for ruta in self._carpeta("invalid"):
            with self.subTest(archivo=os.path.basename(ruta)):
                with open(ruta, encoding="utf-8") as f:
                    _, errores = tokenizar(f.read())
                self.assertGreater(len(errores), 0)


if __name__ == "__main__":
    unittest.main()
