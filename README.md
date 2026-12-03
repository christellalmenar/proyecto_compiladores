# Proyecto Compiladores - Fase 1: Análisis Léxico

## Descripción

Este proyecto implementa el Analizador Léxico (Scanner) para un lenguaje de programación sencillo.
El analizador léxico lee código fuente, reconoce los tokens válidos (palabras reservadas, identificadores, literales, operadores y delimitadores) y reporta errores léxicos indicando la posición exacta (línea y columna).

## Archivos del proyecto

- `main.py`: Punto de entrada del programa. Lee un archivo de código fuente desde la línea de comandos y ejecuta el análisis léxico.
- `lexer.py`: Módulo que implementa la lógica del analizador léxico.
- `tests/caso_valido.txt`: Archivo con código correcto, sin errores léxicos.
- `tests/caso_error.txt`: Archivo con código que contiene al menos tres errores léxicos intencionales para probar la detección de errores.

## Cómo ejecutar

1. Abre una terminal en el directorio raíz del proyecto, donde se encuentran `main.py` y `lexer.py`.

2. Ejecuta el analizador léxico con un archivo de prueba:

```bash
python main.py tests/caso_valido.txt
```
