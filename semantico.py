# semantico.py

class Symbol:
    def __init__(self, name, category, typ, scope, line, param_types=None, return_type=None):
        self.name = name
        self.category = category  # variable, parametro, funcion
        self.typ = typ  # int, float, string, void, or function signature
        self.scope = scope
        self.line = line
        self.param_types = param_types if param_types else []
        self.return_type = return_type
    
    def __str__(self):
        if self.category == 'funcion':
            params = ', '.join(self.param_types)
            return f"{self.name} | {self.category} | {self.return_type}({params}) | {self.scope} | {self.line}"
        else:
            return f"{self.name} | {self.category} | {self.typ} | {self.scope} | {self.line}"


class SemanticError(Exception):
    def __init__(self, message, line, column):
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        return f"[ERROR SEMÁNTICO] {self.message} en Posición: [Línea {self.line}, Col {self.column}]"


class SymbolTable:
    def __init__(self):
        self.scopes = [{}]  # pila de ámbitos
        self.scope_names = ['global']
        self.scope_stack = ['global']
        self.all_symbols = []
    
    def open_scope(self, scope_name):
        self.scopes.append({})
        self.scope_names.append(scope_name)
        self.scope_stack.append(scope_name)
    
    def close_scope(self):
        scope = self.scopes.pop()
        self.scope_names.pop()
        self.scope_stack.pop()
        for sym in scope.values():
            self.all_symbols.append(sym)
    
    def current_scope(self):
        return self.scopes[-1]

    def current_scope_name(self):
        return ' > '.join(self.scope_stack)
    
    def insert(self, symbol):
        scope = self.current_scope()
        if symbol.name in scope:
            return False
        scope[symbol.name] = symbol
        return True
    
    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None


class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.errors = []
        self.current_function = None

        # Declarar función predefinida imprimir
        imprimir_symbol = Symbol(
            name='imprimir', category='funcion', typ=None,
            scope='global', line=0, param_types=None,
            return_type='void'
        )
        self.symbol_table.insert(imprimir_symbol)

    def error(self, message, line, column):
        self.errors.append(SemanticError(message, line, column))

    def visit(self, node):
        # Método genérico de visita - debes adaptar según estructura de tu AST
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        if hasattr(node, 'children'):
            for child in node.children:
                self.visit(child)

    # Ejemplo simple para if
    def visit_If(self, node):
        cond_type = self.visit(node.condition)
        if cond_type not in ('int', 'float', 'error'):
            self.error(f"La condición del 'if' debe ser numérica, se encontró '{cond_type}'", node.line, node.column)
        self.symbol_table.open_scope(f"bloque L{node.line}")
        for stmt in node.body:
            self.visit(stmt)
        self.symbol_table.close_scope()

    def print_errors(self):
        for e in self.errors:
            print(e)

    def print_symbol_table(self):
        print("=== TABLA DE SÍMBOLOS ===")
        print(f"{'Nombre':<18} | {'Categoría':<10} | {'Tipo':<15} | {'Ámbito':<22} | {'Línea'}")
        print("-" * 80)
        # Imprime símbolos abiertos y cerrados
        for sym in self.symbol_table.all_symbols + list(self.symbol_table.current_scope().values()):
            print(f"{sym.name:<18} | {sym.category:<10} | {str(sym.typ):<15} | {sym.scope:<22} | {sym.line}")

    def analyze(self, ast_root):
        self.visit(ast_root)
        while len(self.symbol_table.scopes) > 1:
            self.symbol_table.close_scope()
