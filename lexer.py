class Lexer:
    def __init__(self, codigo):
        self.codigo = codigo
        self.pos = 0
        self.linea = 1
        self.columna = 1
        self.longitud = len(codigo)

        self.reservadas = {
            "if": "PR_IF",
            "else": "PR_ELSE",
            "while": "PR_WHILE",
            "return": "PR_RETURN",
            "int": "PR_INT",
            "float": "PR_FLOAT",
            "string": "PR_STRING",
            "void": "PR_VOID"
        }

        self.operadores = {
            "==": "OP_EQ",
            "!=": "OP_NEQ",
            "<=": "OP_LE",
            ">=": "OP_GE",
            "<": "OP_LT",
            ">": "OP_GT",
            "=": "OP_ASSIGN",
            "+": "OP_PLUS",
            "-": "OP_MINUS",
            "*": "OP_MULT",
            "/": "OP_DIV"
        }

        self.delimitadores = {
            "(": "DEL_LPAREN",
            ")": "DEL_RPAREN",
            "{": "DEL_LBRACE",
            "}": "DEL_RBRACE",
            ",": "DEL_COMMA",
            ";": "DEL_SEMICOLON"
        }

    def current_char(self):
        if self.pos >= self.longitud:
            return None
        return self.codigo[self.pos]

    def advance(self):
        char = self.current_char()
        if char == '\n':
            self.linea += 1
            self.columna = 1
        else:
            self.columna += 1
        self.pos += 1

    def peek(self):
        nxt = self.pos + 1
        if nxt >= self.longitud:
            return None
        return self.codigo[nxt]

    def tokenize(self):
        while self.pos < self.longitud:
            char = self.current_char()

            if char in ' \t\n':
                self.advance()
                continue

            if char == '/':
                nxt = self.peek()
                if nxt == '/':  # Comentario línea
                    self.advance()
                    self.advance()
                    while self.current_char() not in [None, '\n']:
                        self.advance()
                    continue
                elif nxt == '*':  # Comentario multilínea
                    self.advance()
                    self.advance()
                    while True:
                        c = self.current_char()
                        if c is None:
                            yield self.error("Comentario multilínea no cerrado")
                            return
                        if c == '*' and self.peek() == '/':
                            self.advance()
                            self.advance()
                            break
                        else:
                            self.advance()
                    continue

            if char.isalpha() or char == '_':
                yield self.token_id_or_reserved()
                continue

            if char.isdigit():
                yield self.token_number()
                continue

            if char == '"':
                yield self.token_string()
                continue

            two_char_op = char + (self.peek() or '')
            if two_char_op in self.operadores:
                tipo = self.operadores[two_char_op]
                lexema = two_char_op
                pos = (self.linea, self.columna)
                self.advance()
                self.advance()
                yield self.formato_token(tipo, lexema, pos)
                continue

            if char in self.operadores:
                # Evitar malformaciones numéricas tipo '3.14.15'
                if char == '.' and self.peek() and self.peek().isdigit():
                    yield self.error(f"Punto '.' fuera de contexto", (self.linea, self.columna))
                    self.advance()
                    continue
                tipo = self.operadores[char]
                lexema = char
                pos = (self.linea, self.columna)
                self.advance()
                yield self.formato_token(tipo, lexema, pos)
                continue

            if char in self.delimitadores:
                tipo = self.delimitadores[char]
                lexema = char
                pos = (self.linea, self.columna)
                self.advance()
                yield self.formato_token(tipo, lexema, pos)
                continue

            yield self.error(f"Carácter no reconocido '{char}'")
            self.advance()

    def token_id_or_reserved(self):
        start_line = self.linea
        start_col = self.columna
        lexema = ""
        while self.current_char() and (self.current_char().isalnum() or self.current_char() == '_'):
            lexema += self.current_char()
            self.advance()

        tipo = self.reservadas.get(lexema, "ID")
        return self.formato_token(tipo, lexema, (start_line, start_col))

    def token_number(self):
        start_line = self.linea
        start_col = self.columna
        lexema = ""
        tiene_punto = False

        while True:
            char = self.current_char()
            if char is None:
                break
            if char.isdigit():
                lexema += char
                self.advance()
            elif char == '.' and not tiene_punto and self.peek() and self.peek().isdigit():
                tiene_punto = True
                lexema += char
                self.advance()
            else:
                break

        tipo = "FLOAT_LITERAL" if tiene_punto else "INT_LITERAL"
        return self.formato_token(tipo, lexema, (start_line, start_col))

    def token_string(self):
        start_line = self.linea
        start_col = self.columna
        lexema = ""
        self.advance()  # saltar la comilla inicial
        while True:
            char = self.current_char()
            if char is None or char == '\n':
                return self.error("Cadena no cerrada", (start_line, start_col))
            if char == '"':
                self.advance()
                break
            lexema += char
            self.advance()
        return self.formato_token("STRING_LITERAL", lexema, (start_line, start_col))

    def formato_token(self, tipo, lexema, pos):
        linea, columna = pos
        return {
            'type': tipo,
            'lexeme': lexema,
            'line': linea,
            'column': columna
        }

    def error(self, mensaje, pos=None):
        if pos is None:
            pos = (self.linea, self.columna)
        linea, columna = pos
        return f"[ERROR LÉXICO] {mensaje} en Posición: [Línea {linea}, Col {columna}]"
