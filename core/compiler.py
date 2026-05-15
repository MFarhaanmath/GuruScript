from llvmlite import ir

class Compiler:
    def __init__(self):
        self.binding = {}
        self.module = ir.Module(name="guruscript")
        self.builder = None
        self.func = None
        
        # Initialize internal standard functions (like print mapping)
        self._setup_builtins()

    def _setup_builtins(self):
        # Map printf function signature for output handling
        printf_ty = ir.FunctionType(ir.IntType(32), [ir.PointerType(ir.IntType(8))], var_arg=True)
        self.printf = ir.Function(self.module, printf_ty, name="printf")

    def compile(self, ast):
        for node in ast:
            self._resolve(node)

    def _resolve(self, node):
        node_type = node[0]
        attributes = node[1]
        
        if node_type == 'fun_def':
            self._handle_function_definition(attributes)
        elif node_type == 'variable':
            self._handle_variable_assignment(attributes)
        elif node_type == 'function_call':
            self._handle_function_call(attributes)
        elif node_type == 'if_statement':
            self._handle_if_statement(attributes)
        elif node_type == 'while_statement':
            self._handle_while_statement(attributes)
        elif node_type == 'return':
            return self._handle_return(attributes)

    def _handle_function_definition(self, attr):
        name = attr['name']
        ret_type_str = attr['return']
        body = attr['body']
        params = attr['def_params']

        # Determine return type mapping
        ret_type = ir.IntType(32) if ret_type_str == 'int' else ir.VoidType()
        
        # Parse parameter types
        param_types = []
        for p in params:
            if p and p['type'] == 'int':
                param_types.append(ir.IntType(32))
            elif p and p['type'] == 'float':
                param_types.append(ir.FloatType())

        func_type = ir.FunctionType(ret_type, param_types)
        self.func = ir.Function(self.module, func_type, name=name)
        
        entry_block = self.func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(entry_block)

        # Allocate variables for function arguments
        for i, p in enumerate(params):
            if p:
                arg_ptr = self.builder.alloca(param_types[i], name=p['name'])
                self.builder.store(self.func.args[i], arg_ptr)
                self.binding[p['name']] = arg_ptr

        for statement in body:
            self._resolve(statement)

    def _handle_variable_assignment(self, attr):
        name = attr['name']
        val_node = attr['value']
        value = self._evaluate_expression(val_node)

        if name not in self.binding:
            # Allocate stack memory for new tracking pointer
            ptr = self.builder.alloca(value.type, name=name)
            self.binding[name] = ptr
        
        self.builder.store(value, self.binding[name])

    def _handle_function_call(self, attr):
        name = attr['name']
        params = attr['params']

        if name == 'print':
            # Handle stdout parsing strings safely
            eval_params = []
            for p in params:
                eval_val = self._evaluate_expression(p)
                if isinstance(eval_val.type, ir.ArrayType) and eval_val.type.element == ir.IntType(8):
                    # Local cast structural tracking strings to pointers
                    ptr = self.builder.alloca(eval_val.type)
                    self.builder.store(eval_val, ptr)
                    zero = ir.Constant(ir.IntType(32), 0)
                    eval_val = self.builder.gep(ptr, [zero, zero])
                eval_params.append(eval_val)
            
            return self.builder.call(self.printf, eval_params)
        
        # General functional compilation rules mapping
        func = self.module.get_global(name)
        eval_params = [self._evaluate_expression(p) for p in params if p]
        return self.builder.call(func, eval_params)

    def _handle_if_statement(self, attr):
        test_node = attr['test']
        body = attr['body']
        
        condition = self._evaluate_expression(test_node)
        
        if_true_block = self.func.append_basic_block("if.true")
        end_block = self.func.append_basic_block("if.end")
        
        self.builder.cbranch(condition, if_true_block, end_block)
        
        self.builder.position_at_start(if_true_block)
        for stmt in body:
            self._resolve(stmt)
        if not self.builder.block.is_terminated:
            self.builder.branch(end_block)
            
        self.builder.position_at_start(end_block)

    def _handle_while_statement(self, attr):
        test_node = attr['test']
        body = attr['body']

        loop_cond_block = self.func.append_basic_block("while.cond")
        loop_body_block = self.func.append_basic_block("while.body")
        end_block = self.func.append_basic_block("while.end")

        self.builder.branch(loop_cond_block)
        self.builder.position_at_start(loop_cond_block)
        
        condition = self._evaluate_expression(test_node)
        self.builder.cbranch(condition, loop_body_block, end_block)

        self.builder.position_at_start(loop_body_block)
        for stmt in body:
            self._resolve(stmt)
            
        if not self.builder.block.is_terminated:
            self.builder.branch(loop_cond_block)

        self.builder.position_at_start(end_block)

    def _handle_return(self, attr):
        val_node = attr['value']
        value = self._evaluate_expression(val_node)
        return self.builder.ret(value)

    def _evaluate_expression(self, node):
        node_type = node[0]
        attr = node[1]

        if node_type == 'Int':
            return ir.Constant(ir.IntType(32), int(attr['value']))
        elif node_type == 'Float':
            return ir.Constant(ir.FloatType(), float(attr['value']))
        elif node_type == 'String':
            # Clean inner evaluation structures out of literals
            clean_str = attr['value'].strip('"\'').encode('utf-8').decode('unicode_escape') + '\0'
            return ir.Constant(ir.ArrayType(ir.IntType(8), len(clean_str)), bytearray(clean_str.encode('utf-8')))
        elif node_type == 'Name':
            var_name = attr['value']
            ptr = self.binding[var_name]
            return self.builder.load(ptr, name=var_name)
        elif node_type == 'function_call':
            return self._handle_function_call(attr)
        elif node_type == 'Expression':
            return self._compile_binary_operations(attr)

    def _compile_binary_operations(self, attr):
        op = attr['op']
        lhs = self._evaluate_expression(attr['lhs'])
        rhs = self._evaluate_expression(attr['rhs'])

        # Basic scalar LLVM generation bindings
        if op == '+': return self.builder.add(lhs, rhs)
        if op == '-': return self.builder.sub(lhs, rhs)
        if op == '*': return self.builder.mul(lhs, rhs)
        if op == '/': return self.builder.sdiv(lhs, rhs)
        if op == '%': return self.builder.srem(lhs, rhs)
        
        # Comparison logic maps
        if op in ['==', '!=', '<', '<=', '>', '>=']:
            return self.builder.icmp_signed(op, lhs, rhs)
            
        raise RuntimeError(f"Unknown operations encountered: {op}")