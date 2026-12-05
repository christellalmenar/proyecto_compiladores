# intermedio.py

class Cuadruplo:
    def __init__(self, op, arg1, arg2, res):
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2
        self.res = res

    def __str__(self):
        return f"({self.op}, {self.arg1}, {self.arg2}, {self.res})"

class GeneradorCodigoIntermedio:
    def __init__(self):
        self.cuadruplos = []
        self.temp_count = 0
        self.label_count = 0
        self.ambito_actual = 'global'
        self.tabla_variables = {}  # nombre -> tipo completo, con manejo de ámbitos si quieres
        self.funciones = {}        # nombre -> info retorno y parámetros

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, op, arg1, arg2, res):
        cuad = Cuadruplo(op, arg1, arg2, res)
        self.cuadruplos.append(cuad)
        return cuad

    # Ejemplo: generación para expresiones binarias (+, -, *, /)
    def generar_expresion_binaria(self, nodo):
        left = self.generar_expresion(nodo.left)
        right = self.generar_expresion(nodo.right)
        res = self.new_temp()

        tipo_left = getattr(nodo.left, 'type', None)
        tipo_right = getattr(nodo.right, 'type', None)

        # Promoción implícita int->float
        if tipo_left == 'int' and tipo_right == 'float':
            t_temp = self.new_temp()
            self.emit('itof', left, '-', t_temp)
            left = t_temp

        elif tipo_right == 'int' and tipo_left == 'float':
            t_temp = self.new_temp()
            self.emit('itof', right, '-', t_temp)
            right = t_temp

        self.emit(nodo.op, left, right, res)
        return res

    def generar_expresion(self, nodo):
        if nodo is None:
            return None

        if nodo.tipo == 'constante':
            return str(nodo.valor)

        elif nodo.tipo == 'variable':
            return nodo.nombre

        elif nodo.tipo == 'op_binaria':
            return self.generar_expresion_binaria(nodo)

        elif nodo.tipo == 'op_unaria':
            arg = self.generar_expresion(nodo.operando)
            res = self.new_temp()
            self.emit('neg', arg, '-', res)
            return res

        elif nodo.tipo == 'llamada_funcion':
            args_vals = []
            for arg in nodo.argumentos:
                val = self.generar_expresion(arg)
                args_vals.append(val)
            for val in args_vals:
                self.emit('param', val, '-', '-')
            res = self.new_temp()
            self.emit('call', nodo.nombre_funcion, str(len(args_vals)), res)
            return res

        else:
            return None

    def generar_asignacion(self, nodo):
        # nodo tiene nodo.left (variable) y nodo.right (expresión)
        res_exp = self.generar_expresion(nodo.right)
        self.emit('=', res_exp, '-', nodo.left.nombre)

    def generar_funcion(self, nodo):
        # nodo.nombre, nodo.parametros (lista), nodo.cuerpo
        params = [p.type for p in nodo.parametros]
        self.emit('func', nodo.nombre, ', '.join(params), '-')

        for sentencia in nodo.cuerpo:
            self.generar_sentencia(sentencia)

        self.emit('end_func', '-', '-', '-')

    def generar_sentencia(self, nodo):
        # Aquí decides tipo de sentencia y llamas a funciones
        if nodo.tipo == 'asignacion':
            self.generar_asignacion(nodo)
        elif nodo.tipo == 'expresion':
            self.generar_expresion(nodo.expresion)
        elif nodo.tipo == 'return':
            if nodo.valor:
                val = self.generar_expresion(nodo.valor)
                self.emit('return', val, '-', '-')
            else:
                self.emit('return', '-', '-', '-')
        elif nodo.tipo == 'if':
            self.generar_if(nodo)
        elif nodo.tipo == 'while':
            self.generar_while(nodo)
        # Más sentencias a implementar según necesidad

    def generar_if(self, nodo):
        t_cond = self.generar_expresion(nodo.condicion)
        l_else = self.new_label()
        l_end = self.new_label()

        self.emit('if_false', t_cond, '-', l_else)

        for s in nodo.cuerpo:
            self.generar_sentencia(s)

        self.emit('goto', '-', '-', l_end)
        self.emit('label', '-', '-', l_else)

        if hasattr(nodo, 'sino') and nodo.sino:
            for s in nodo.sino:
                self.generar_sentencia(s)

        self.emit('label', '-', '-', l_end)

    def generar_while(self, nodo):
        l_inicio = self.new_label()
        l_fin = self.new_label()

        self.emit('label', '-', '-', l_inicio)

        t_cond = self.generar_expresion(nodo.condicion)
        self.emit('if_false', t_cond, '-', l_fin)

        for s in nodo.cuerpo:
            self.generar_sentencia(s)

        self.emit('goto', '-', '-', l_inicio)
        self.emit('label', '-', '-', l_fin)

    def imprimir_cuadruplos(self):
        print("=== CÓDIGO INTERMEDIO (TRES DIRECCIONES) ===")
        for i, cuad in enumerate(self.cuadruplos):
            print(f"{i}: {cuad.op} {cuad.arg1} {cuad.arg2} {cuad.res}")
