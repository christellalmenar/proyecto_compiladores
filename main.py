import sys
from lexer import Lexer

def main():
    if len(sys.argv) != 2:
        print("Uso: python main.py <ruta_archivo>")
        return

    archivo = sys.argv[1]
    try:
        with open(archivo, 'r', encoding='utf-8') as f:
            codigo = f.read()
    except FileNotFoundError:
        print(f"Archivo no encontrado: {archivo}")
        return

    lexer = Lexer(codigo)
    for token_or_error in lexer.tokenize():
        print(token_or_error)

if __name__ == "__main__":
    main()
