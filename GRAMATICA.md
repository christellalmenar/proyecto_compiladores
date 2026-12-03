# Gramática del lenguaje

## 1. Gramática EBNF

Los símbolos entre comillas son tokens del lexer.

```ebnf
programa       ::= { declaracion | sentencia } ;

tipo           ::= "int" | "float" | "string" | "void" ;

declaracion    ::= tipo ID "(" [ parametros ] ")" bloque
                 | tipo variable { "," variable } ";" ;

variable       ::= ID [ "=" expresion ] ;

parametros     ::= parametro { "," parametro } ;
parametro      ::= tipo ID ;

sentencia      ::= declaracion
                 | bloque
                 | if_statement
                 | while_statement
                 | for_statement
                 | return_statement
                 | expresion_statement
                 | ";" ;

bloque         ::= "{" { declaracion | sentencia } "}" ;

if_statement   ::= "if" "(" expresion ")" sentencia
                   [ "else" sentencia ] ;

while_statement ::= "while" "(" expresion ")" sentencia ;

for_statement  ::= "for" "(" for_inicio ";" [ expresion ] ";"
                   [ expresion ] ")" sentencia ;

for_inicio     ::= declaracion
                 | expresion
                 | vacío ;

return_statement ::= "return" [ expresion ] ";" ;

expresion_statement ::= [ expresion ] ";" ;

expresion      ::= asignacion ;

asignacion     ::= igualdad [ "=" asignacion ] ;

igualdad       ::= relacional { ("==" | "!=") relacional } ;

relacional     ::= aditiva { ("<" | ">" | "<=" | ">=") aditiva } ;

aditiva        ::= multiplicativa { ("+" | "-") multiplicativa } ;

multiplicativa ::= unaria { ("*" | "/") unaria } ;

unaria         ::= "-" unaria
                 | primaria ;

primaria       ::= ID
                 | INT_LITERAL
                 | FLOAT_LITERAL
                 | STRING_LITERAL
                 | llamada
                 | "(" expresion ")" ;

llamada        ::= ID "(" [ argumentos ] ")" ;

argumentos     ::= expresion { "," expresion } ;
