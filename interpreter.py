#Group Members: Jo-Anna Martinez, Tashana Henry, Justin Mais, Keston Cole, Alva Watson
#Redax Language - Interpreter (Semantic Analysis + Execution) 

#Error Types 

class RedaxError(Exception):
    """Base class for every runtime error in Redax try/catch can catch."""
    def __init__(self, message, line=None):
        self.message = message
        self.line = line
        super().__init__(message)

    def __str__(self):
        loc = f"(line {self.line})" if self.line is not None else ""
        return f"{self.message} {loc}"

class RedaxNameError(RedaxError):
    """Undefined variable, function, method or class."""
    pass

class RedaxTypeError(RedaxError):
    """An operation was attempted on an incompatible type."""
    pass

class RedaxZeroDivisionError(RedaxError):
    """Division or modulo by zero"""
    pass

class RedaxIndexError(RedaxError):
    """List/dict index or key that does not exist."""
    pass

#Internal Control Flow Signals 
#Not redax erros; just plain python exceptions 

class _BreakSignal(Exception):
    pass

class _ContinueSignal(Exception):
    pass

class _ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value

#Scope - see report section
class Environment:
    """One lexical scope: its own bindings, plus a link to its parent."""
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent
    
    def define_var(self, name, value):
        """'let' always creates/overwrites a binding in this scope."""
        self.vars[name] = value

    def set_var(self, name, value, line=None):
        """Bare assignment: update aan existing binding anywhere up the chain."""
        env = self 
        while env is not None: 
            if name in env.vars: 
                env.vars[name] = value
                return
            env = env.parent
        raise RedaxNameError(f"Cannot assign to undeclared variable '{name}' (use 'let' to declare it first)", line)
    
    def get(self, name, line=None):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise RedaxNameError(f"Undefined variable '{name}'", line)

#Callable 
class RedaxFunction: 
    """A user-defined `func` used for class methods."""
    def __init__(self, name, params, body, closure_env):
        self.name = name
        self.params = params
        self.body = body #list of statement nodes
        self.closure_env = closure_env #scope the function was defined in 

class RedaxLambda: 
    """A `lambda params -> expr` single-expression body, implicit return."""
    def __init__(self, params, expr, closure_env):
        self.params = params
        self.expr = expr #single expression node
        self.closure_env = closure_env #scope the function was defined in

class RedaxClass:
    """A `class Name [extends Parent] ... end` definition."""
    def __init__(self, name, parent, field_stmts,methods, env):
        self.name = name
        self.parent = parent # RedaxClass or None
        self.field_stmts = field_stmts #list of field statement nodes ('let', ..) statements
        self.methods = methods #dict of method name -> RedaxFunction
        self.env = env #scope the class was defined in
    def find_method(self, name):
        """Walk from this class up through its parents (inheritance)."""
        klass = self 
        while klass is not None:
            if name in klass.methods:
                return klass.methods[name]
            klass = klass.parent
        return None
    
class RedaxInstance:
    """A new ClassName(...) result its own field storage & a link to its class."""
    def __init__(self, klass):
        self.klass = klass
        self.fields ={}

#Intepreter 
class Interpreter:
    def __init__(self, output=None):
        # `output` lets the CLI capture printed lines instead of writing
        # straight to stdout -- also handy for automated testing.
        self._output = output if output is not None else []
        self.global_env = Environment()
 
    def run(self, ast):
        """Entry point: ast is the ('block', [statements]) root node."""
        _, statements = ast
        self.exec_block(statements, self.global_env)
        return self._output
 
    # -- helpers ------------------------------------------------------
 
    @staticmethod
    def _to_list(body):
        """Normalize a try/catch body, which parser.py may hand back as
        either a `statements` list OR a single `statement` tuple, into a
        plain list either way (see the grammar's 4-way try_stmt rule)."""
        if body is None:
            return []
        if isinstance(body, list):
            return body
        return [body]
 
    # -- statement execution -------------------------------------------
 
    def exec_block(self, statements, env):
        for stmt in statements:
            self.exec_stmt(stmt, env)
 
    def exec_stmt(self, node, env):
        if node is None:
            return
        tag = node[0]
        method = getattr(self, f'_exec_{tag}', None)
        if method is not None:
            method(node, env)
        else:
            # Every other tag (num, str, var, call, binop, method_call, ...)
            # is a plain EXPRESSION being used as a statement -- this is
            # exactly what `expression SEMICOLON` and the func_call /
            # method_call_stmt statement alternatives produce, since they
            # reuse the identical AST shape as their expression forms.
            self.eval_expr(node, env)
 
    def _exec_let(self, node, env):
        _, name, expr = node
        env.define_var(name, self.eval_expr(expr, env))
 
    def _exec_assign(self, node, env):
        _, name, expr = node
        env.set_var(name, self.eval_expr(expr, env))
 
    def _exec_assign_index(self, node, env):
        _, name, idx_expr, val_expr = node
        target = env.get(name)
        idx = self.eval_expr(idx_expr, env)
        val = self.eval_expr(val_expr, env)
        if isinstance(target, list):
            if not isinstance(idx, int):
                raise RedaxTypeError(f"List index must be an integer, got {type(idx).__name__}")
            if not (0 <= idx < len(target)):
                raise RedaxIndexError(f"List index {idx} out of range")
            target[idx] = val
        elif isinstance(target, dict):
            target[idx] = val
        else:
            raise RedaxTypeError(f"'{name}' is not a list or dict, cannot index-assign")
 
    def _exec_assign_attr(self, node, env):
        _, name, field, expr = node
        instance = env.get(name)
        if not isinstance(instance, RedaxInstance):
            raise RedaxTypeError(f"'{name}' is not an object, cannot set attribute '{field}'")
        instance.fields[field] = self.eval_expr(expr, env)
 
    def _exec_assign_op(self, node, env):
        _, name, op, expr = node
        current = env.get(name)
        rhs = self.eval_expr(expr, env)
        combined = self._apply_binop(op, current, rhs)
        env.set_var(name, combined)
 
    def _exec_display(self, node, env):
        _, items = node
        parts = [self._stringify(self.eval_expr(item, env)) for item in items]
        self._output.append(''.join(parts))
 
    def _exec_if(self, node, env):
        _, cond, then_block, else_block = node
        if self._truthy(self.eval_expr(cond, env)):
            self.exec_block(then_block, Environment(parent=env))
        elif else_block:
            self.exec_block(else_block, Environment(parent=env))
 
    def _exec_while(self, node, env):
        _, cond, body = node
        while self._truthy(self.eval_expr(cond, env)):
            try:
                self.exec_block(body, Environment(parent=env))
            except _BreakSignal:
                break
            except _ContinueSignal:
                continue
 
    def _exec_for(self, node, env):
        _, var, start_expr, end_expr, body = node
        i = self.eval_expr(start_expr, env)
        end = self.eval_expr(end_expr, env)
        while i <= end:  # inclusive, per the grammar's own comment
            loop_env = Environment(parent=env)
            loop_env.define_var(var, i)
            try:
                self.exec_block(body, loop_env)
            except _BreakSignal:
                break
            except _ContinueSignal:
                pass
            i += 1
 
    def _exec_func(self, node, env):
        _, name, params, body = node
        env.define_var(name, RedaxFunction(name, params, body, env))
 
    def _exec_class(self, node, env):
        _, name, parent_name, body = node
        parent_class = None
        if parent_name is not None:
            parent_class = env.get(parent_name)
            if not isinstance(parent_class, RedaxClass):
                raise RedaxTypeError(f"'{parent_name}' is not a class, cannot extend it")
        field_stmts = [s for s in body if s is not None and s[0] == 'let']
        methods = {}
        for s in body:
            if s is not None and s[0] == 'func':
                _, mname, mparams, mbody = s
                methods[mname] = RedaxFunction(mname, mparams, mbody, env)
        env.define_var(name, RedaxClass(name, parent_class, field_stmts, methods, env))
 
    def _exec_return(self, node, env):
        _, expr = node
        raise _ReturnSignal(self.eval_expr(expr, env))
 
    def _exec_try(self, node, env):
        _, try_body, catch_body = node
        try:
            self.exec_block(self._to_list(try_body), Environment(parent=env))
        except RedaxError:
            self.exec_block(self._to_list(catch_body), Environment(parent=env))
 
    def _exec_break(self, node, env):
        raise _BreakSignal()
 
    def _exec_continue(self, node, env):
        raise _ContinueSignal()
 
    def _exec_pass(self, node, env):
        pass
 
    # -- expression evaluation ------------------------------------------
 
    def eval_expr(self, node, env):
        tag = node[0]
        method = getattr(self, f'_eval_{tag}', None)
        if method is None:
            raise RedaxError(f"Unknown expression node: {tag}")
        return method(node, env)
 
    def _eval_num(self, node, env):
        return node[1]
 
    def _eval_str(self, node, env):
        return node[1]
 
    def _eval_bool(self, node, env):
        # p_return_stmt's bare-`return` case emits ('bool', 'null') instead
        # of the dedicated ('null',) node -- handle that quirk here so a
        # bare `return` evaluates to a real null rather than the string
        # "null" or crashing on a non-boolean value.
        value = node[1]
        if value == 'null':
            return None
        return value
 
    def _eval_null(self, node, env):
        return None
 
    def _eval_var(self, node, env):
        name = node[1]
        line = node[2] if len(node) > 2 else None
        return env.get(name, line)
 
    def _eval_uminus(self, node, env):
        val = self.eval_expr(node[1], env)
        self._require_number(val, '-')
        return -val
 
    def _eval_not(self, node, env):
        val = self.eval_expr(node[1], env)
        return not self._truthy(val)
 
    def _eval_binop(self, node, env):
        _, op, left_node, right_node = node
        left = self.eval_expr(left_node, env)
        right = self.eval_expr(right_node, env)
        return self._apply_binop(op, left, right)
 
    def _eval_cmp(self, node, env):
        _, op, left_node, right_node = node
        left = self.eval_expr(left_node, env)
        right = self.eval_expr(right_node, env)
        return self._apply_compare(op, left, right)
 
    def _eval_logic(self, node, env):
        _, op, left_node, right_node = node
        left = self.eval_expr(left_node, env)
        if op == 'and':
            return self.eval_expr(right_node, env) if self._truthy(left) else left
        if op == 'or':
            return left if self._truthy(left) else self.eval_expr(right_node, env)
        raise RedaxError(f"Unknown logical operator '{op}'")
 
    def _eval_in(self, node, env):
        _, left_node, right_node = node
        left = self.eval_expr(left_node, env)
        right = self.eval_expr(right_node, env)
        if isinstance(right, (list, str, dict, tuple)):
            return left in right
        raise RedaxTypeError(f"'in' requires a list, string, dict, or tuple on the right, got {type(right).__name__}")
 
    def _eval_index(self, node, env):
        _, name, idx_node = node
        base = env.get(name)
        idx = self.eval_expr(idx_node, env)
        try:
            if isinstance(base, list):
                if not isinstance(idx, int):
                    raise RedaxTypeError(f"List index must be an integer, got {type(idx).__name__}")
                return base[idx]
            if isinstance(base, dict):
                if idx not in base:
                    raise RedaxIndexError(f"Key {idx!r} not found in dict '{name}'")
                return base[idx]
            if isinstance(base, str):
                return base[idx]
            raise RedaxTypeError(f"'{name}' is not indexable ({type(base).__name__})")
        except IndexError:
            raise RedaxIndexError(f"Index {idx} out of range for '{name}'")
 
    def _eval_attr(self, node, env):
        _, name, field = node
        instance = env.get(name)
        if not isinstance(instance, RedaxInstance):
            raise RedaxTypeError(f"'{name}' is not an object, has no attribute '{field}'")
        if field not in instance.fields:
            raise RedaxNameError(f"'{instance.klass.name}' object has no attribute '{field}'")
        return instance.fields[field]
 
    def _eval_list(self, node, env):
        return [self.eval_expr(item, env) for item in node[1]]
 
    def _eval_dict(self, node, env):
        return {k: self.eval_expr(v, env) for k, v in node[1].items()}
 
    def _eval_tuple(self, node, env):
        return tuple(self.eval_expr(item, env) for item in node[1])
 
    def _eval_lambda(self, node, env):
        _, params, expr = node
        return RedaxLambda(params, expr, env)
 
    def _eval_call_builtin(self, node, env):
        _, name, arg_nodes = node
        args = [self.eval_expr(a, env) for a in arg_nodes]
        return self._call_builtin(name, args)
 
    def _eval_call(self, node, env):
        _, name, arg_nodes = node
        callee = env.get(name)
        args = [self.eval_expr(a, env) for a in arg_nodes]
        return self._invoke(callee, args, context_name=name)
 
    def _eval_method_call(self, node, env):
        _, obj_name, method_name, arg_nodes = node
        instance = env.get(obj_name)
        if not isinstance(instance, RedaxInstance):
            raise RedaxTypeError(f"'{obj_name}' is not an object, cannot call method '{method_name}'")
        method = instance.klass.find_method(method_name)
        if method is None:
            raise RedaxNameError(f"'{instance.klass.name}' has no method '{method_name}'")
        args = [self.eval_expr(a, env) for a in arg_nodes]
        return self._invoke_method(method, instance, args)
 
    def _eval_new(self, node, env):
        _, class_name, arg_nodes = node
        klass = env.get(class_name)
        if not isinstance(klass, RedaxClass):
            raise RedaxTypeError(f"'{class_name}' is not a class")
        instance = RedaxInstance(klass)
        # Set default fields from the whole inheritance chain, base class first,
        # so a subclass's own `let` statements can override an inherited default.
        chain = []
        k = klass
        while k is not None:
            chain.append(k)
            k = k.parent
        for k in reversed(chain):
            for field_stmt in k.field_stmts:
                _, fname, fexpr = field_stmt
                instance.fields[fname] = self.eval_expr(fexpr, k.env)
        # Constructor convention: a method named `init`, if defined anywhere
        # in the chain, runs automatically with the `new` call's arguments.
        init_method = klass.find_method('init')
        if init_method is not None:
            args = [self.eval_expr(a, env) for a in arg_nodes]
            self._invoke_method(init_method, instance, args)
        return instance
 
    # -- calling / invocation --------------------------------------------
 
    def _invoke(self, callee, args, context_name=None):
        if isinstance(callee, RedaxFunction):
            if len(args) != len(callee.params):
                raise RedaxError(
                    f"Function '{callee.name}' expects {len(callee.params)} argument(s), got {len(args)}")
            call_env = Environment(parent=callee.closure_env)  # closures capture defining scope
            for pname, val in zip(callee.params, args):
                call_env.define_var(pname, val)
            try:
                self.exec_block(callee.body, call_env)
            except _ReturnSignal as r:
                return r.value
            return None
        if isinstance(callee, RedaxLambda):
            if len(args) != len(callee.params):
                raise RedaxError(f"Lambda expects {len(callee.params)} argument(s), got {len(args)}")
            call_env = Environment(parent=callee.closure_env)
            for pname, val in zip(callee.params, args):
                call_env.define_var(pname, val)
            return self.eval_expr(callee.expr, call_env)  # single expression -> implicit return
        raise RedaxTypeError(f"'{context_name or callee}' is not callable")
 
    def _invoke_method(self, method, instance, args):
        if len(args) != len(method.params):
            raise RedaxError(
                f"Method '{method.name}' expects {len(method.params)} argument(s), got {len(args)}")
        call_env = Environment(parent=method.closure_env)  # closes over class-definition scope
        call_env.define_var('self', instance)               # 'self' is always implicitly available
        call_env.define_var('this', instance)                # 'this' works as an alias too
        for pname, val in zip(method.params, args):
            call_env.define_var(pname, val)
        try:
            self.exec_block(method.body, call_env)
        except _ReturnSignal as r:
            return r.value
        return None
 
    # -- built-in functions -----------------------------------------------
 
    def _call_builtin(self, name, args):
        if name == 'len':
            try:
                return len(args[0])
            except TypeError:
                raise RedaxTypeError(f"len() argument has no length ({type(args[0]).__name__})")
        if name == 'type':
            return self._type_name(args[0])
        if name == 'int':
            return int(args[0])
        if name == 'float':
            return float(args[0])
        if name == 'str':
            return self._stringify(args[0])
        if name == 'range':
            return list(range(*[int(a) for a in args]))
        if name == 'enumerate':
            return [tuple(pair) for pair in enumerate(args[0])]
        raise RedaxError(f"Unknown builtin '{name}'")
 
    @staticmethod
    def _type_name(value):
        if isinstance(value, bool):
            return 'bool'
        if isinstance(value, int):
            return 'int'
        if isinstance(value, float):
            return 'float'
        if isinstance(value, str):
            return 'string'
        if isinstance(value, list):
            return 'list'
        if isinstance(value, dict):
            return 'dict'
        if isinstance(value, tuple):
            return 'tuple'
        if value is None:
            return 'null'
        if isinstance(value, RedaxInstance):
            return value.klass.name
        if isinstance(value, (RedaxFunction, RedaxLambda)):
            return 'function'
        return type(value).__name__
 
    # -- operator semantics ----------------------------------------------
 
    def _apply_binop(self, op, left, right):
        if op == '+':
            if isinstance(left, str) or isinstance(right, str):
                return self._stringify(left) + self._stringify(right)
            if isinstance(left, list) and isinstance(right, list):
                return left + right
            self._require_number(left, op)
            self._require_number(right, op)
            return left + right
        if op == '-':
            self._require_number(left, op)
            self._require_number(right, op)
            return left - right
        if op == '*':
            self._require_number(left, op)
            self._require_number(right, op)
            return left * right
        if op == '/':
            self._require_number(left, op)
            self._require_number(right, op)
            if right == 0:
                raise RedaxZeroDivisionError("Division by zero attempted but not allowed")
            result = left / right
            if isinstance(left, int) and isinstance(right, int) and left % right == 0:
                return left // right
            return result
        if op == '%':
            self._require_number(left, op)
            self._require_number(right, op)
            if right == 0:
                raise RedaxZeroDivisionError("Modulo by zero attempted but not allowed")
            return left % right
        if op == '^':
            self._require_number(left, op)
            self._require_number(right, op)
            return left ** right
        raise RedaxError(f"Unknown operator '{op}'")
 
    def _apply_compare(self, op, left, right):
        if op == '==':
            return left == right
        if op == '!=':
            return left != right
        both_numbers = isinstance(left, (int, float)) and not isinstance(left, bool) and \
            isinstance(right, (int, float)) and not isinstance(right, bool)
        both_strings = isinstance(left, str) and isinstance(right, str)
        if not (both_numbers or both_strings):
            raise RedaxTypeError(
                f"Cannot compare {type(left).__name__} with {type(right).__name__} using '{op}'")
        if op == '<':
            return left < right
        if op == '>':
            return left > right
        if op == '<=':
            return left <= right
        if op == '>=':
            return left >= right
        raise RedaxError(f"Unknown comparison operator '{op}'")
 
    @staticmethod
    def _require_number(value, op):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise RedaxTypeError(
                f"Type error: operator '{op}' requires a number, got {type(value).__name__} ({value!r})")
 
    @staticmethod
    def _truthy(value):
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return value != 0
        if isinstance(value, (str, list, dict, tuple)):
            return len(value) > 0
        return bool(value)

    @staticmethod
    def _stringify(value):
        if value is None:
            return "null"
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        if isinstance(value, list):
            return '[' + ', '.join(Interpreter._stringify(v) for v in value) + ']'
        if isinstance(value, tuple):
            return '(' + ', '.join(Interpreter._stringify(v) for v in value) + ')'
        if isinstance(value, dict):
            return '{' + ', '.join(f"{k}: {Interpreter._stringify(v)}" for k, v in value.items()) + '}'
        if isinstance(value, RedaxInstance):
            return f"<{value.klass.name} instance>"
        if isinstance(value, (RedaxFunction, RedaxLambda)):
            return "<function>"
        return str(value)