class ASTNode:
    def __init__(self, tipo, valor=None, hijos=None, linea=None, columna=None):
        self.tipo = tipo
        self.valor = valor
        self.hijos = hijos or []
        self.linea = linea
        self.columna = columna

    def imprimir(self, nivel=0):
        indent = "    " * nivel
        print(f"{indent}{self.tipo}" + (f": {self.valor}" if self.valor else ""))
        for hijo in self.hijos:
            if isinstance(hijo, ASTNode):
                hijo.imprimir(nivel + 1)
            else:
                print(f"{indent}    {hijo}")

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def advance(self):
        self.pos += 1

    def check(self, tipo):
        tok = self.current()
        return tok and tok['type'] == tipo

    def expect(self, tipo):
        tok = self.current()
        if tok is None or tok['type'] != tipo:
            self.error(f"Se esperaba '{tipo}' pero se encontró '{tok['type'] if tok else 'EOF'}'", tok)
            return False
        self.advance()
        return True

    def error(self, mensaje, token=None):
        if token:
            msg = f"[ERROR SINTÁCTICO] {mensaje} en Posición: [Línea {token['line']}, Col {token['column']}]"
        else:
            msg = f"[ERROR SINTÁCTICO] {mensaje} en Posición: [EOF]"
        print(msg)
        self.errors.append(msg)
        self.panic_mode()

    def panic_mode(self):
        sincronizadores = {'DEL_SEMICOLON', 'DEL_RBRACE'}
        while self.current() and self.current()['type'] not in sincronizadores:
            self.advance()
        if self.current() and self.current()['type'] in sincronizadores:
            self.advance()

    def parse(self):
        nodes = []
        while self.current():
            stmt = self.statement()
            if stmt:
                nodes.append(stmt)
            else:
                break
        return ASTNode('Programa', hijos=nodes)

    def statement(self):
        tok = self.current()
        if tok is None:
            return None
        if tok['type'] == 'PR_IF':
            return self.if_statement()
        if tok['type'] == 'PR_RETURN':
            return self.return_statement()
        if tok['type'] in ('PR_INT', 'PR_FLOAT', 'PR_STRING', 'PR_VOID'):
            return self.declaration()
        if tok['type'] == 'DEL_LBRACE':
            return self.block()
        return self.expression_statement()

    def if_statement(self):
        tok_if = self.current()
        self.advance()
        if not self.expect('DEL_LPAREN'):
            return None
        condicion = self.expression()
        if not self.expect('DEL_RPAREN'):
            return None
        then_stmt = self.statement()
        else_stmt = None
        if self.check('PR_ELSE'):
            self.advance()
            else_stmt = self.statement()
        hijos = [condicion, then_stmt]
        if else_stmt:
            hijos.append(else_stmt)
        return ASTNode('IfStatement', hijos=hijos, linea=tok_if['line'], columna=tok_if['column'])

    def return_statement(self):
        tok_return = self.current()
        self.advance()
        expr = None
        if not self.check('DEL_SEMICOLON'):
            expr = self.expression()
        self.expect('DEL_SEMICOLON')
        return ASTNode('ReturnStatement', hijos=[expr] if expr else [], linea=tok_return['line'], columna=tok_return['column'])

    def declaration(self):
        tok_tipo = self.current()
        self.advance()
        if not self.check('ID'):
            self.error("Se esperaba un identificador después del tipo", self.current())
            return None
        tok_id = self.current()
        self.advance()
        expr = None
        if self.check('OP_ASSIGN'):
            self.advance()
            expr = self.expression()
        if not self.expect('DEL_SEMICOLON'):
            return None
        hijos = [ASTNode('Variable', valor=tok_id['lexeme'], linea=tok_id['line'], columna=tok_id['column'])]
        if expr:
            hijos.append(expr)
        return ASTNode('Declaration', valor=tok_tipo['lexeme'], hijos=hijos, linea=tok_tipo['line'], columna=tok_tipo['column'])

    def block(self):
        tok_lbrace = self.current()
        self.advance()
        stmts = []
        while self.current() and self.current()['type'] != 'DEL_RBRACE':
            stmt = self.statement()
            if stmt:
                stmts.append(stmt)
            else:
                break
        self.expect('DEL_RBRACE')
        return ASTNode('Block', hijos=stmts, linea=tok_lbrace['line'], columna=tok_lbrace['column'])

    def expression_statement(self):
        expr = self.expression()
        self.expect('DEL_SEMICOLON')
        return ASTNode('ExpressionStatement', hijos=[expr])

    # Aquí implementamos la expresión con precedencias

    def expression(self):
        return self.assignment()

    def assignment(self):
        node = self.equality()
        if self.check('OP_ASSIGN'):
            op = self.current()
            self.advance()
            right = self.assignment()
            node = ASTNode('Asignacion', valor=op['lexeme'], hijos=[node, right], linea=op['line'], columna=op['column'])
        return node

    def equality(self):
        node = self.relational()
        while self.check('OP_EQ') or self.check('OP_NEQ'):
            op = self.current()
            self.advance()
            right = self.relational()
            node = ASTNode('OpBinaria', valor=op['lexeme'], hijos=[node, right], linea=op['line'], columna=op['column'])
        return node

    def relational(self):
        node = self.additive()
        while self.check('OP_LT') or self.check('OP_GT') or self.check('OP_LE') or self.check('OP_GE'):
            op = self.current()
            self.advance()
            right = self.additive()
            node = ASTNode('OpBinaria', valor=op['lexeme'], hijos=[node, right], linea=op['line'], columna=op['column'])
        return node

    def additive(self):
        node = self.multiplicative()
        while self.check('OP_PLUS') or self.check('OP_MINUS'):
            op = self.current()
            self.advance()
            right = self.multiplicative()
            node = ASTNode('OpBinaria', valor=op['lexeme'], hijos=[node, right], linea=op['line'], columna=op['column'])
        return node

    def multiplicative(self):
        node = self.unary()
        while self.check('OP_MULT') or self.check('OP_DIV'):
            op = self.current()
            self.advance()
            right = self.unary()
            node = ASTNode('OpBinaria', valor=op['lexeme'], hijos=[node, right], linea=op['line'], columna=op['column'])
        return node

    def unary(self):
        if self.check('OP_MINUS'):
            op = self.current()
            self.advance()
            operand = self.unary()
            return ASTNode('OpUnaria', valor=op['lexeme'], hijos=[operand], linea=op['line'], columna=op['column'])
        else:
            return self.primary()

    def primary(self):
        tok = self.current()
        if tok is None:
            self.error("Se esperaba una expresión pero se encontró el final del archivo")
            return None

        if tok['type'] in ('ID', 'INT_LITERAL', 'FLOAT_LITERAL', 'STRING_LITERAL'):
            self.advance()
            return ASTNode('LiteralOrId', valor=tok['lexeme'], linea=tok['line'], columna=tok['column'])

        if self.check('DEL_LPAREN'):
            self.advance()
            expr = self.expression()
            self.expect('DEL_RPAREN')
            return expr

        self.error(f"Se esperaba una expresión válida y se encontró '{tok['lexeme']}'", tok)
        self.advance()
        return None
