# Proyecto Final de Compiladores
Compilador para un lenguaje tipo C, escrito en Python puro (sin PLY, ANTLR, Flex ni otras librerías externas). Recibe un archivo fuente, lo analiza, genera código intermedio y produce un archivo `.asm` ejecutable en el simulador MARS 4.5.
---
## Integrantes
- Cristell Stephanie Almenar González — AG22-I04-001 
- Kevin Alexander Medina Morán  — MM19-I04-001  
- Nelson Homero Castro Rodriguez — CR22_I01-002  
---
## Manual de Usuario
### Requisitos
- Python 3.8 o superior (sin dependencias externas).  
- Java 8 o superior y [`Mars4_5.jar`](https://courses.missouristate.edu/kenvollmar/mars/) para ejecutar el ensamblador.
### Compilar un Programa
```bash
python main.py tests/caso_valido.txt
Esto ejecuta todas las fases y, si no hay errores, genera tests/caso_valido.asm junto al archivo fuente. El programa termina con código 0 si no hubo errores y 1 si los hubo.

Opciones (pueden combinarse)
Opción	Descripción
--tokens	Imprime la lista de tokens (Fase 1)
--ast	Imprime el Árbol de Sintaxis Abstracta (Fase 2)
--cuadruplos	Imprime la tabla de cuádruplos (Fase 4A)
--asm	Muestra el ensamblador MIPS generado (Fase 4B)
Ejecutar código en MARS
Desde consola
bash


java -jar Mars4_5.jar nc tests/caso_valido.asm
nc evita el mensaje de copyright para ver solo la salida del programa.

Desde interfaz gráfica
Abrir Mars4_5.jar
File > Open y seleccionar el archivo .asm
Presionar Assemble (F3) y Run (F5)
La salida aparece en la pestaña Run I/O
Estructura del Proyecto


main.py          # Punto de entrada: ejecuta todas las fases en orden
lexer.py         # Fase 1: Analizador léxico
sintactico.py    # Fase 2: Parser descendente recursivo + AST
semantico.py     # Fase 3: Tabla de símbolos + verificación de tipos
intermedio.py    # Fase 4A: Generación de cuádruplos (código intermedio)
mips.py          # Fase 4B: Generador de ensamblador MIPS para MARS
GRAMATICA.md     # Gramática en EBNF, precedencia y recuperacion de errores
tests/           # Casos de prueba y archivos generados
Resumen de las Fases


Código fuente ──[Lexer]──> Tokens ──[Parser]──> AST ──[Semántico]──> AST decorado + tabla de símbolos
              ──[Intermedio]──> Cuádruplos ──[MIPS]──> programa.asm ──> MARS
Fase	Entrada	Salida	Errores detectados
1. Léxico	Programa fuente	Lista de tokens	Carácter no reconocido, cadena o comentario no cerrado
2. Sintáctico	Tokens	Árbol sintaxis (AST)	Tokens faltantes o inesperados (modo pánico)
3. Semántico	AST	AST decorado + tabla símbolos	Declaraciones duplicadas, variables no declaradas, tipos incompatibles, errores en return y llamadas
4A. Código Intermedio	AST decorado	Cuádruplos	—
4B. Código MIPS	Cuádruplos	Archivo .asm	División por cero, recursión infinita, función sin return (en tiempo ejecución)
Cada fase se ejecuta solo si la anterior fue exitosa.

Casos de Prueba
Archivo	Descripción	Salida esperada en MARS
tests/caso_valido.txt	Promedio de 3 notas con funciones	Promedio y estado (Aprobado/Reprobado)
tests/caso_recursion.txt	Función recursiva ejemplo Fibonacci	Serie de Fibonacci
tests/caso_error_division.txt	División por cero para error de ejecución	Mensaje de error de división
Extras
Incluye ejemplos para:

Optimización de código intermedio (como plegado constante).
Soporte básico para floats y strings (parcial).
Documentación completa con la convención de llamadas y memoria.
Contacto
Para dudas o comentarios, contacta a los integrantes listados arriba.

Este proyecto fue realizado como parte de la materia de Compiladores en la Universidad de Sonsonate.



