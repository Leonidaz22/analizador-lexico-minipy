// ── MiniPyLexer.g4 ─────────────────────────────────────────────────────────
// Reglas léxicas de MiniPy escritas en notación de ANTLR 4.
//
// Este archivo es la DEFINICIÓN FORMAL equivalente a src/rules.py. El lexer
// del proyecto está implementado a mano en Python con el módulo `re`
// (la especificación permite ANTLR, Flex "o una implementación manual"), así
// que no hace falta generar nada con ANTLR para ejecutarlo.
//
// Lo que ANTLR no expresa solo con reglas, y que src/lexer.py hace en código:
//   * INDENT / DEDENT a partir de la sangría (pila de niveles).
//   * Ignorar NEWLINE dentro de ( ) y [ ].
//   * Los mensajes de error LEX01..LEX10 con línea y columna.

lexer grammar MiniPyLexer;

// ── Palabras reservadas (van antes que IDENTIFIER) ────────────────────────
KEYWORD
    : 'if' | 'elif' | 'else' | 'while' | 'def' | 'return' | 'print'
    | 'and' | 'or' | 'not' | 'True' | 'False' | 'break' | 'continue' | 'pass'
    ;

// ── Errores que se reconocen como lexema completo ─────────────────────────
// (en ANTLR el lexema más largo gana, así "123abc" no se parte en 123 + abc)
BAD_IDENT_DIGIT : DIGIT+ [a-zA-Z_] [a-zA-Z0-9_]* ;            // LEX02
BAD_FLOAT       : DIGIT+ '.' DIGIT+ [a-zA-Z_] [a-zA-Z0-9_]*   // LEX04: 2.5kg
                | DIGIT+ '.'                                  // LEX04: 3.
                | '.' DIGIT+                                  // LEX04: .5
                ;
BAD_INT         : '0' DIGIT+ ;                                // LEX05: 007

// ── Identificadores y literales ───────────────────────────────────────────
IDENTIFIER   : [a-zA-Z_] [a-zA-Z0-9_]* ;
NUMBER_FLOAT : DIGIT+ '.' DIGIT+ ;
NUMBER_INT   : DIGIT+ ;
STRING       : '"' ( ~["\\\r\n] | '\\' . )* '"'
             | '\'' ( ~['\\\r\n] | '\\' . )* '\''
             ;
UNCLOSED_STRING : ["'] ~[\r\n]* ;                             // LEX06

// ── Operadores (los de dos caracteres primero) ────────────────────────────
OPERATOR
    : '**' | '//' | '==' | '!=' | '<=' | '>=' | '+=' | '-=' | '*=' | '/='
    | '+' | '-' | '*' | '/' | '%' | '=' | '<' | '>'
    ;

// ── Delimitadores ─────────────────────────────────────────────────────────
DELIMITER : '(' | ')' | '[' | ']' | ':' | ',' | ';' ;

// ── Lo que se descarta ────────────────────────────────────────────────────
NEWLINE : '\r'? '\n' ;
COMMENT : '#' ~[\r\n]* -> skip ;
WS      : [ \t]+ -> skip ;

// ── Cualquier otro carácter: símbolo desconocido (LEX01) ──────────────────
// (los identificadores con ñ, á, $, @ se detectan en src/lexer.py como LEX03)
UNKNOWN : . ;

fragment DIGIT : [0-9] ;
