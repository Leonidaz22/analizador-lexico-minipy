# MiniPy — Analizador Léxico

MiniPy es un lenguaje pequeño con sintaxis tipo Python (bloques por sangría, sin llaves ni `;` obligatorios), pensado para aprender cómo funciona un compilador. Este repositorio contiene su **analizador léxico**: lee un programa `.mpy` y produce la lista de tokens, o la lista de errores léxicos con línea y columna.

## Información del Curso
- **Materia:** Programación de Sistemas de Base I
- **Institución:** Universidad Autónoma de Tamaulipas — Facultad de Ingeniería Tampico
- **Carrera:** Ingeniería en Sistemas Computacionales
- **Semestre / Grupo:** 8.º semestre, grupo K (2026)
- **Profesor:** Muñoz Quintero Dante Adolfo

## Integrantes del Equipo
| Nombre | Matrícula |
|---|---|
| Teran Ramirez Leonardo Alonso | 2223330200 |
| Rocha Coronado Carlos Julian | |
| Rosales Pereles Denisse Ariadna | |
| Reyes Alejo Emiliano | |

## Descripción del Lenguaje
MiniPy maneja enteros, flotantes y cadenas; variables; operadores aritméticos, relacionales, lógicos y de asignación compuesta; `if / elif / else`, `while`, funciones con `def` / `return`, listas con `[ ]` y `print`. Los bloques se marcan con `:` y una sangría de **4 espacios**; los comentarios empiezan con `#`.

```python
# factorial de 5
def factorial(n):
    resultado = 1
    while n > 1:
        resultado = resultado * n
        n -= 1
    return resultado

print(factorial(5))
```

## Tokens Reconocidos
| Categoría | Ejemplos | Expresión regular |
|---|---|---|
| `KEYWORD` | `if elif else while def return print and or not True False break continue pass` | identificador que está en la lista de reservadas |
| `IDENTIFIER` | `x`, `total`, `mi_var`, `variable1` | `[A-Za-z_][A-Za-z0-9_]*` |
| `NUMBER_INT` | `0`, `42`, `1024` | `\d+` (sin ceros a la izquierda) |
| `NUMBER_FLOAT` | `3.14`, `0.5` | `\d+\.\d+` |
| `STRING` | `"hola"`, `'adiós'` | `"([^"\\\n]\|\\.)*"` o con comilla simple |
| `OPERATOR` | `+ - * / // % ** = == != < > <= >= += -= *= /=` | lista, de más largo a más corto |
| `DELIMITER` | `( ) [ ] : , ;` | lista |
| `NEWLINE` / `INDENT` / `DEDENT` | fin de línea, abrir y cerrar bloque | calculados a partir de la sangría |
| `EOF` | fin de archivo | — |

Los comentarios (`#...`) y espacios se reconocen y se descartan.

### Errores léxicos detectados
| Código | Error | Ejemplo |
|---|---|---|
| LEX01 | Símbolo desconocido | `x = 10 $ 2` |
| LEX02 | Identificador que empieza con dígito | `123abc = 5` |
| LEX03 | Identificador con carácter no permitido | `@var`, `año`, `precio$` |
| LEX04 | Flotante mal formado | `3.`, `.5`, `2.5kg` |
| LEX05 | Entero con ceros a la izquierda | `007` |
| LEX06 | Cadena sin cerrar | `"hola` |
| LEX07 | Tabulador en la sangría | `\tprint(x)` |
| LEX08 | Sangría que no es múltiplo de 4 | 3 espacios |
| LEX09 | Sangría inconsistente | regresar a un nivel que no existía |
| LEX10 | Fin de archivo con `(` o `[` abierto | `lista = [1, 2,` |

El lexer **no se detiene** en el primer error: lo reporta, salta el lexema y sigue, así que un solo análisis muestra todos los errores.

## Cómo ejecutar
Requisitos: Python 3.9 o superior. No usa librerías externas.

```bash
git clone https://github.com/Leonidaz22/analizador-lexico-minipy.git
cd analizador-lexico-minipy
python src/main.py tests/valid/programa1.mpy
```

Opciones:

| Opción | Efecto |
|---|---|
| `-o archivo.txt` | guarda la salida en un archivo de texto |
| `-p` | muestra `[línea:columna]` de cada token |
| `-s` | oculta los tokens de estructura (NEWLINE, INDENT, DEDENT, EOF) |
| `-r` | agrega un resumen con el número de tokens por categoría |
| `-c` | salida a color en la terminal |

Pruebas automáticas (19 pruebas):
```bash
python -m unittest discover -s tests -v
```

En Windows usa `python` o `py`; en Linux/macOS puede ser `python3`.

## Ejemplos de uso
Entrada `tests/invalid/errores1.mpy`:
```
x = 10 $ 2
y = x ? 3
```
Salida (`python src/main.py tests/invalid/errores1.mpy -s`):
```
Token List:
   1: (IDENTIFIER, "x")
   2: (OPERATOR, "=")
   3: (NUMBER_INT, "10")
   4: (NUMBER_INT, "2")
   ...
Error List:
  Línea 2, Columna 8: [LEX01] Símbolo desconocido: '$' no pertenece al lenguaje
    2 | x = 10 $ 2
      |        ^
```
Las salidas completas de todos los casos están en `tests/salidas/`.

## Estructura
```
analizador-lexico-minipy/
├── README.md  ·  LICENSE  ·  .gitignore
├── src/
│   ├── main.py      ← punto de entrada, opciones y formato de salida
│   ├── lexer.py     ← lógica del analizador (sangría, tokens, recuperación de errores)
│   ├── tokens.py    ← tipos de token, palabras reservadas y clase Token
│   ├── rules.py     ← expresiones regulares de cada token
│   └── errors.py    ← catálogo de errores LEX01..LEX10 y su formato
├── grammar/MiniPyLexer.g4   ← las mismas reglas en notación ANTLR
├── tests/
│   ├── valid/       ← programa1..4.mpy
│   ├── invalid/     ← errores1..4.mpy
│   ├── salidas/     ← salida .txt del lexer para cada archivo
│   └── test_lexer.py
├── docs/
│   ├── entregable_final.pdf
│   └── diagrama_automata.png
└── capturas/
```
