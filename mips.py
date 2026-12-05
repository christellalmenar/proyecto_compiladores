# mips.py

class GeneradorMIPS:
    def __init__(self, cuadruplos):
        self.cuadruplos = cuadruplos
        self.codigo = []
        self.labels = set()
        self.indent = "    "
        self.seccion_data = []
        self.seccion_text = []
        # Control de variables globales, locales, temporales
        self.var_direccion = {}  # nombre -> offset o etiqueta

    def generar(self):
        self.emit_data()
        self.emit_text()
        self.emit_codigo()
        return '\n'.join(self.seccion_data + [''] + self.seccion_text + [''] + self.codigo)

    def emit_data(self):
        self.seccion_data.append(".data")
        self.seccion_data.append(".align 2")
        self.seccion_data.append("__depth: .word 0")
        self.seccion_data.append('__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"')
        self.seccion_data.append('__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"')
        self.seccion_data.append('.text')
        self.seccion_text.append(".globl main")

    def emit_text(self):
        self.seccion_text.append("main:")
        self.seccion_text.append(f"{self.indent}li $t0, -8")
        self.seccion_text.append(f"{self.indent}and $sp, $sp, $t0      # alinea pila a 8 bytes")
        self.seccion_text.append(f"{self.indent}move $fp, $sp")
        # Inicio: llamada a main si existe
        if any(cuad.op == 'call' and cuad.arg1 == 'main' for cuad in self.cuadruplos):
            self.seccion_text.append(f"{self.indent}jal f_main")
            self.seccion_text.append(f"{self.indent}li $v0, 10")
            self.seccion_text.append(f"{self.indent}syscall")

    def emit_codigo(self):
        for i, cuad in enumerate(self.cuadruplos):
            self.codigo.append(f"# {i}: {cuad.op} {cuad.arg1} {cuad.arg2} {cuad.res}")

            if cuad.op == '=':
                self.emit_asignacion(cuad)
            elif cuad.op in ('+', '-', '*', '/'):
                self.emit_aritmetica(cuad)
            elif cuad.op in ('<', '>', '<=', '>=', '==', '!='):
                self.emit_comparacion(cuad)
            elif cuad.op == 'neg':
                self.emit_negacion(cuad)
            elif cuad.op == 'if_false':
                self.emit_if_false(cuad)
            elif cuad.op == 'goto':
                self.codigo.append(f"j {cuad.res}")
            elif cuad.op == 'label':
                self.codigo.append(f"{cuad.res}:")
            elif cuad.op == 'param':
                self.emit_param(cuad)
            elif cuad.op == 'call':
                self.emit_call(cuad)
            elif cuad.op == 'return':
                self.emit_return(cuad)
            elif cuad.op == 'func':
                self.emit_func(cuad)
            elif cuad.op == 'end_func':
                self.emit_end_func()
            elif cuad.op == 'halt':
                self.emit_halt()
            else:
                self.codigo.append(f"# Operación no implementada: {cuad.op}")

    def emit_asignacion(self, cuad):
        # t = a  -> sw valor a dirección de t
        self.codigo.append(f"lw $t0, {cubicar(cuad.arg1)}")
        self.codigo.append(f"sw $t0, {cubicar(cuad.res)}")

    def emit_aritmetica(self, cuad):
        op_map = {'+':'add', '-':'sub', '*':'mul', '/':'div'}
        self.codigo.append(f"lw $t0, {cubicar(cuad.arg1)}")
        self.codigo.append(f"lw $t1, {cubicar(cuad.arg2)}")
        if cuad.op == '/':
            self.codigo.append("beq $t1, $zero, __err_div")
            self.codigo.append("div $t0, $t1")
            self.codigo.append("mflo $t0")
        else:
            self.codigo.append(f"{op_map[cuad.op]} $t0, $t0, $t1")
        self.codigo.append(f"sw $t0, {cubicar(cuad.res)}")

    def emit_comparacion(self, cuad):
        comp_map = {
            '<': 'slt',
            '>': 'sgt',
            '<=': 'sle',
            '>=': 'sge',
            '==': 'seq',
            '!=': 'sne'
        }
        self.codigo.append(f"lw $t0, {cubicar(cuad.arg1)}")
        self.codigo.append(f"lw $t1, {cubicar(cuad.arg2)}")
        self.codigo.append(f"{comp_map.get(cuad.op, '# cmp_no_impl')} $t0, $t0, $t1")
        self.codigo.append(f"sw $t0, {cubicar(cuad.res)}")

    def emit_negacion(self, cuad):
        self.codigo.append(f"lw $t0, {cubicar(cuad.arg1)}")
        self.codigo.append(f"neg $t0, $t0")
        self.codigo.append(f"sw $t0, {cubicar(cuad.res)}")

    def emit_if_false(self, cuad):
        self.codigo.append(f"lw $t0, {cubicar(cuad.arg1)}")
        self.codigo.append(f"beq $t0, $zero, {cuad.res}")

    def emit_param(self, cuad):
        # No implementado detalle aquí. En Fase B tienes ejemplo.
        pass

    def emit_call(self, cuad):
        # Tampoco implementado completo
        pass

    def emit_return(self, cuad):
        # No implementado completo, ejemplo:
        self.codigo.append(f"# return {cuad.arg1}")

    def emit_func(self, cuad):
        self.codigo.append(f"f_{cuad.arg1}:")
        self.codigo.append(f"{self.indent}addi $sp, $sp, -16")
        self.codigo.append(f"{self.indent}sw $ra, 8($sp)")
        self.codigo.append(f"{self.indent}sw $fp, 0($sp)")
        self.codigo.append(f"{self.indent}move $fp, $sp")
        self.codigo.append(f"{self.indent}addi $sp, $sp, -8  # reservar espacio")

    def emit_end_func(self):
        self.codigo.append("end_func_ret:")
        self.codigo.append(f"{self.indent}lw $ra, 8($sp)")
        self.codigo.append(f"{self.indent}lw $fp, 0($sp)")
        self.codigo.append(f"{self.indent}addi $sp, $sp, 16")
        self.codigo.append(f"{self.indent}jr $ra")

    def emit_halt(self):
        self.codigo.append("li $v0, 10")
        self.codigo.append("syscall")

def cubicar(operand):
    # Traduce nombre u operativo a dirección o registro en MIPS.
    # Simplificación: asumimos etiqueta o variable con offset o etiqueta en .data
    if isinstance(operand, str):
        if operand.isdigit() or (operand.startswith('-') and operand[1:].isdigit()):
            return operand
        if operand.startswith('t'):  # temporal
            return f"{operand}"  # en realidad necesita offset
        # Variable global o etiqueta
        return f"{operand}"
    return operand
