import sys
from lexer import Lexer
from sintactico import Parser
from semantico import SemanticAnalyzer

def main():
    if len(sys.argv) != 2:
        print("Uso: python main.py <archivo_fuente>")
        sys.exit(1)

    ruta = sys.argv[1]
    try:
        with open(ruta, 'r', encoding='utf-8') as f:
            codigo = f.read()
    except (FileNotFoundError, IOError) as e:
        print(f"Error al abrir el archivo '{ruta}': {e}")
        sys.exit(1)

    lexer = Lexer(codigo)
    tokens_or_errors = list(lexer.tokenize())

    tokens = []
    errores_lex = False

    for item in tokens_or_errors:
        if isinstance(item, dict):  # Token válido
            print(f"[TOKEN] Tipo: {item['type']:<13} | Lexema: '{item['lexeme']}' | Posición: [Línea {item['line']}, Col {item['column']}]")
            tokens.append(item)
        else:
            print(item)  # Error léxico
            errores_lex = True

    if errores_lex:
        print("Errores léxicos detectados. No se realizará análisis sintáctico y semántico.")
        sys.exit(1)

    parser = Parser(tokens)
    ast = parser.parse()

    if hasattr(parser, 'errors') and parser.errors:
        print(f"Errores sintácticos: {len(parser.errors)}")
        sys.exit(1)
    else:
        print("Análisis sintáctico completado sin errores.")
        print("AST:")
        if ast:
            ast.imprimir()
        else:
            print("No se pudo construir el AST.")

    # Análisis semántico
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)

    print("=== ANÁLISIS SEMÁNTICO ===")
    if analyzer.errors:
        analyzer.print_errors()
        print(f"\nErrores semánticos: {len(analyzer.errors)}")
        print(f"Resultado: {len(analyzer.errors)} error(es) encontrados")
    else:
        print("Análisis semántico completado sin errores.")

    analyzer.print_symbol_table()

if __name__ == "__main__":
    main()
