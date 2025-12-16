#Georgios Dimoudis AM5212
#Georgios Strouggis AM5357
#Gia ton teliko kwdika kai mono den exoume kanei swsth ylopoihsh twn synarthsewn
TOKENS_CHAR = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZαάβγδεέζηήθιίκλμνξοόπρσςτυύφχψωώΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
TOKENS_NUM = '0123456789'
TOKENS_ARITH = ["+", "-", "*", "/"]
TOKENS_COMP = ["<", ">", "=", "<=", ">=", "<>"]
TOKENS_SET = [":="]
TOKENS_SEP = [";", ","]
TOKENS_GROUP = ["(", ")", "[", "]"]
TOKENS_COM = ["{", "}"]
TOKENS_PARAM = ["%"]
TOKENS_KEYWORDS = ["πρόγραμμα", "δήλωση", "εάν", "τότε", "αλλιώς", "εάν_τέλος", "επανάλαβε", "μέχρι", "όσο",
                   "όσο_τέλος", "για", "έως", "με_βήμα", "για_τέλος", "διάβασε", "γράψε", "συνάρτηση", "διαδικασία",
                   "διαπροσωπεία", "είσοδος", "έξοδος", "αρχή_συνάρτησης", "τέλος_συνάρτησης", "αρχή_διαδικασίας",
                   "τέλος_διαδικασίαs", "αρχή_προγράμματος", "τέλος_προγράμματος", "ή", "και", "όχι", "εκτέλεσε"]
TOKENS_IGNORE = ["\t", "\n", " "]

class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token('{self.type}': '{self.value}', line={self.line})"


class Quad:
    def __init__(self, op, x, y, z):
        self.op = op
        self.x = x
        self.y = y
        self.z = z

    def setOp(self, op):
        self.op = op

    def setX(self, x):
        self.x = x

    def setY(self, y):
        self.y = y

    def setZ(self, z):
        self.z = z


class Entity:
    def __init__(self, name, type_):
        self.name = name
        self.type = type_
        self.startQuad = None
        self.framelength = None
        self.value = None
        self.parMode = None
        self.offset = None
        self.inputValues = None

    def __repr__(self):
        attrs = []
        attrs.append(f"name='{self.name}'")
        attrs.append(f"type={self.type}")

        if self.offset is not None:
            attrs.append(f"offset={self.offset}")
        if self.startQuad is not None:
            attrs.append(f"startQuad={self.startQuad}")
        if self.framelength is not None:
            attrs.append(f"framelength={self.framelength}")
        if self.value is not None:
            attrs.append(f"value={self.value}")
        if self.parMode:
            attrs.append(f"parMode={self.parMode}")
        if self.inputValues:
            attrs.append(f"inputValues={self.inputValues}")

        return f"Entity({', '.join(attrs)})"


class Scope:
    def __init__(self, nesting_level, enclosing_scope=None):
        self.entities = []
        self.nesting_level = nesting_level
        self.enclosing_scope = enclosing_scope
        self.frame_offset = 12

    def add_entity(self, entity):
        if entity.type != "διαδικασία" and entity.type != "συνάρτηση":
            entity.offset = self.frame_offset
            self.frame_offset += 4
        self.entities.append(entity)
        return entity


class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = -1
        self.current_char = None
        self.line = 1
        self.proceed()

    def proceed(self):
        self.pos += 1
        if self.pos < len(self.text):
            self.current_char = self.text[self.pos]
            if self.current_char == "\n":
                self.line += 1
        else:
            self.current_char = None

    def get_token(self):
        tokens = []
        while self.current_char is not None:
            blank_word = ""
            if self.current_char in TOKENS_IGNORE:
                self.proceed()
            elif self.current_char in TOKENS_CHAR:
                while self.current_char is not None and (
                        self.current_char in TOKENS_CHAR or self.current_char == "_" or self.current_char in TOKENS_NUM):
                    if len(blank_word) > 30:
                        print('Word length exceeded 30 characters')
                        raise SystemExit()
                    blank_word += self.current_char
                    self.proceed()
                if blank_word in TOKENS_KEYWORDS:
                    tokens.append(Token("keyword", blank_word, self.line))
                else:
                    tokens.append(Token("ID", blank_word, self.line))
            elif self.current_char in TOKENS_NUM:
                while self.current_char is not None and self.current_char in TOKENS_NUM:
                    blank_word += self.current_char
                    self.proceed()
                tokens.append(Token("number", blank_word, self.line))
            elif self.current_char in TOKENS_COMP:
                while self.current_char is not None and self.current_char in TOKENS_COMP:
                    blank_word += self.current_char
                    self.proceed()
                tokens.append(Token("comparator", blank_word, self.line))
            elif self.current_char == ":":
                blank_word += self.current_char
                self.proceed()
                if self.current_char == "=":
                    blank_word += self.current_char
                    self.proceed()
                    tokens.append(Token("set", blank_word, self.line))
                else:
                    print('Invalid input, ":" character is unacceptable')
                    raise SystemExit()
            elif self.current_char == "{":
                while self.current_char != "}":
                    self.proceed()
                    if self.current_char == "{":
                        print('Invalid input, nested comments are unacceptable')
                        raise SystemExit()
                    if self.current_char is None:
                        print('Parenthesis never closes')
                        raise SystemExit()
                self.proceed()
            elif self.current_char == "}":
                print('Parenthesis never opens')
                raise SystemExit()
            elif self.current_char in TOKENS_ARITH:
                blank_word += self.current_char
                tokens.append(Token("arithmetic", blank_word, self.line))
                self.proceed()
            elif self.current_char in TOKENS_SEP:
                blank_word += self.current_char
                tokens.append(Token("separator", blank_word, self.line))
                self.proceed()
            elif self.current_char in TOKENS_GROUP:
                blank_word += self.current_char
                tokens.append(Token("grouping", blank_word, self.line))
                self.proceed()
            elif self.current_char in TOKENS_PARAM:
                blank_word += self.current_char
                tokens.append(Token("parameters", blank_word, self.line))
                self.proceed()
            else:
                print('Invalid input, characters are unacceptable')
                raise SystemExit()
        return tokens


class SyntaxAnalyzer:

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = -1
        self.current_token = None
        self.proceed()

        self.quad_list = []
        self.temp_count = 0

        self.scopes = []
        self.current_scope = None
        self.enter_scope()
        self.current_scope = self.scopes[0]
        self.current_function = None
        self.input_values = []

        self.symbol_table_path = "symbol_table.sym"
        with open(self.symbol_table_path, "w", encoding="utf-8") as f:
            f.write("Symbol Table\n" + "=" * 50 + "\n")

    def nextquad(self):
        return (len(self.quad_list) * 10)+10

    def genquad(self, op, x, y, z):
        if len(self.quad_list) == 0:
            quad = (10, Quad(op, x, y, z))
        else:
            quad = (self.nextquad(), Quad(op, x, y, z))
        self.quad_list.append(quad)

    def newtemp(self):
        self.temp_count += 1
        temp_name = f"T_{self.temp_count}"

        temp_entity = Entity(temp_name, "προσωρινή_μεταβλητή")

        temp_entity.offset = self.current_scope.frame_offset
        self.current_scope.add_entity(temp_entity)

        return temp_name

    def emptylist(self):
        return []

    def makelist(self, x):
        return [x]

    def merge(self, list1, list2):
        return list1 + list2

    def backpatch(self, index_list, z):
        for i in index_list:
            for j in self.quad_list:
                if i == j[0]:
                    j[1].setZ(z)

    def enter_scope(self):
        new_scope = Scope(len(self.scopes), self.current_scope)
        self.scopes.append(new_scope)
        self.current_scope = new_scope
        return new_scope

    def exit_scope(self):
        with open(self.symbol_table_path, "a", encoding="utf-8") as f:
            f.write(f"\nScope Level: {self.current_scope.nesting_level}\n")
            if self.current_scope.enclosing_scope:
                f.write(f"Enclosing Scope: Level {self.current_scope.enclosing_scope.nesting_level}\n")
            else:
                f.write("Enclosing Scope: None (Global)\n")
            f.write(f"Frame Length: {self.current_scope.frame_offset} bytes\n\n")
            f.write("Entities:\n")
            for entity in self.current_scope.entities:
                f.write(f"  {entity}\n")
            f.write("-" * 50 + "\n")

        if self.current_function:
            self.current_function.framelength = self.current_scope.frame_offset

        if self.current_scope.enclosing_scope:
            if self.current_scope.enclosing_scope.frame_offset < self.current_scope.frame_offset:
                self.current_scope.enclosing_scope.frame_offset = self.current_scope.frame_offset

            self.current_scope = self.current_scope.enclosing_scope
            self.current_function = None

        self.scopes.pop()

    def find_entity(self, name):
        scope = self.current_scope
        while scope:
            for entity in scope.entities:
                if entity.name == name:
                    return entity
            scope = scope.enclosing_scope
        return None

    def check_variable_declared(self, var_name, line):
        if not self.find_entity(var_name):
            if self.current_function and self.current_function.name == var_name:
                return
            print(f'Error at line {line}: Variable "{var_name}" is not declared')
            raise SystemExit()

    def check_function_declared(self, func_name, line):
        entity = self.find_entity(func_name)
        if not entity or entity.type not in ["συνάρτηση", "διαδικασία"]:
            print(f'Error at line {line}: Function "{func_name}" is not declared')
            raise SystemExit()

    def match(self, expected_tokens):
        token = self.current_token
        if token is not None and token.value in expected_tokens:
            self.proceed()
            return True
        return False

    def proceed(self):
        self.pos += 1
        if self.pos == len(self.tokens):
            self.current_token = None
        else:
            self.current_token = self.tokens[self.pos]

    def relational_oper(self):
        if self.match(TOKENS_COMP):
            return True
        else:
            print(f'Expected "<", ">", "=", "<=", ">=", "<>", got {self.current_token}')
            raise SystemExit()

    def add_oper(self):
        return self.match(["+", "-"])

    def mul_oper(self):
        return self.match(["*", "/"])

    def optional_sign(self):
        if self.add_oper():
            return True
        return True

    def factor(self, target=None):
        current = self.current_token
        if current is None:
            return False
        if current.type == "number":
            val = current.value
            self.proceed()
            return val
        elif self.match(["("]):
            expr_result = self.expression(target)
            if not self.match([")"]):
                print(f'Expected ")", got {self.current_token}')
                raise SystemExit()
            return expr_result
        elif current.type == "ID":
            var_name = current.value
            self.check_variable_declared(var_name, current.line)
            self.proceed()
            if self.idtail():
                return var_name
        return False

    def term(self, target=None):
        left = self.factor()
        if not left:
            return False

        while self.current_token and self.current_token.value in ["*", "/"]:
            op = self.current_token.value
            self.proceed()
            right = self.factor()
            if not right:
                print(f'Expected value after {op}, got {self.current_token}')
                raise SystemExit()

            temp = self.newtemp()
            self.genquad(op, left, right, temp)
            left = temp

        if target:
            self.genquad(":=", left, "_", target)
            return target
        return left

    def expression(self, target=None):
        sign = None
        if self.current_token and self.current_token.value in ["+", "-"]:
            sign = self.current_token.value
            self.proceed()

        left = self.term()
        if not left:
            return False

        if sign == "-":
            temp = self.newtemp()
            self.genquad("-", "0", left, temp)
            left = temp

        while self.current_token and self.current_token.value in ["+", "-"]:
            op = self.current_token.value
            self.proceed()
            right = self.term()
            if not right:
                print(f'Expected value after {op}, got {self.current_token}')
                raise SystemExit()

            temp = self.newtemp()
            self.genquad(op, left, right, temp)
            left = temp

        if target:
            self.genquad(":=", left, "_", target)
            return target
        return left

    def actualpars(self):
        if not self.match(["("]):
            return False

        param_count = 0
        while self.current_token and self.current_token.value != ")":
            if self.current_token.value == "%":
                self.proceed()
                if self.current_token and self.current_token.type == "ID":
                    param_name = self.current_token.value
                    self.check_variable_declared(param_name, self.current_token.line)
                    self.proceed()
                    self.genquad("par", param_name, "ref", "_")
                    param_count += 1
                    if self.current_token and self.current_token.value == ",":
                        self.proceed()
                else:
                    print(
                        f'Error at line {self.current_token.line}: Expected a declared variable after "%", got {self.current_token}')
                    raise SystemExit()
            else:
                if self.current_token and self.current_token.type == "ID":
                    param_name = self.current_token.value
                    self.check_variable_declared(param_name, self.current_token.line)
                    self.proceed()
                    self.genquad("par", param_name, "cv", "_")
                    param_count += 1
                    if self.current_token and self.current_token.value == ",":
                        self.proceed()
                else:
                    print(
                        f'Error at line {self.current_token.line}: Expected a declared variable, got {self.current_token}')
                    raise SystemExit()

        if not self.match([")"]):
            print('Expected ")"')
            raise SystemExit()

        return True

    def actualparlist(self):
        if self.current_token is None or self.current_token.value == ")":
            return True
        if self.actualparitem():
            while self.match([","]):
                if not self.actualparitem():
                    print(f'Expected parameters, got {self.current_token}')
                    raise SystemExit()
        return True

    def actualparitem(self):
        if self.expression():
            return True
        elif self.match(TOKENS_PARAM):
            if self.current_token and self.current_token.type == "ID":
                self.proceed()
                return True
            print(f'Expected value, got {self.current_token}')
            raise SystemExit()
        return False

    def condition(self):
        q_true, q_false = self.boolterm()

        while self.match(["ή"]):
            self.backpatch(q_false, self.nextquad())

            q2_true, q2_false = self.boolterm()

            q_true = self.merge(q_true, q2_true)
            q_false = q2_false

        return q_true, q_false

    def boolterm(self):
        r_true, r_false = self.boolfactor()
        while self.match(["και"]):
            self.backpatch(r_true, self.nextquad())
            r2_true, r2_false = self.boolfactor()
            r_false = self.merge(r_false, r2_false)
            r_true = r2_true
        return r_true, r_false

    def boolfactor(self):
        if self.match(["όχι"]):
            if self.match(["["]):
                r_true, r_false = self.condition()
                if self.match(["]"]):
                    return r_true, r_false
                print(f'Expected "]", got {self.current_token}')
                raise SystemExit()
            print(f'Expected "[", got {self.current_token}')
            raise SystemExit()
        elif self.match(["["]):
            r_true, r_false = self.condition()
            if self.match(["]"]):
                return r_true, r_false
            print(f'Expected "]", got {self.current_token}')
            raise SystemExit()
        elif self.current_token:
            left = self.expression()
            if self.relational_oper():
                relop = self.tokens[self.pos - 1].value
                right = self.expression()
                r_true = self.makelist(self.nextquad())
                self.genquad(relop, left, right, "_")
                r_false = self.makelist(self.nextquad())
                self.genquad("jump", "_", "_", "_")
                return r_true, r_false

        print(f'Expected condition, got {self.current_token}')
        raise SystemExit()

    def step(self):
        if self.match(["με_βήμα"]):
            exp = self.expression()
            if exp:
                return exp
            else:
                print(f'Expected expression, got {self.current_token}')
                raise SystemExit
        return True

    def print_stat(self):
        if self.match(["γράψε"]):
            expr_result = self.expression()
            if expr_result is not False:
                self.genquad("out", expr_result, "_", "_")
                return True
            else:
                print(f'Expected expression, got {self.current_token}')
                raise SystemExit
        return False

    def input_stat(self):
        if self.match(["διάβασε"]):
            current = self.current_token
            if current and current.type == "ID":
                var_name = current.value
                self.check_variable_declared(var_name, current.line)
                self.genquad("in", var_name, "_", "_")
                self.proceed()
                return True
            else:
                print(f'Expected id, got {self.current_token}')
                raise SystemExit()
        return False

    def call_stat(self):
        if self.match(["εκτέλεσε"]):
            current = self.current_token
            if current and current.type == "ID":
                func_name = current.value
                self.check_function_declared(func_name, current.line)
                self.proceed()
                if self.actualpars():
                    self.genquad("call", func_name, "_", "_")
                    return True
            print(f'Expected function call, got {self.current_token}')
            raise SystemExit
        return False

    def idtail(self):
        if self.actualpars():
            return True
        return True

    def assignment_stat(self):
        current = self.current_token
        if current and current.type == "ID":
            target = current.value
            line = current.line
            self.check_variable_declared(target, line)
            if self.input_values and target in self.input_values[0]:
                var_entity = Entity(target, "μεταβλητή")
                self.current_scope.add_entity(var_entity)
            self.proceed()
            if self.match(TOKENS_SET):
                if self.current_token and self.current_token.type == "ID" and \
                        self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1].value == "(":
                    func_name = self.current_token.value
                    self.check_function_declared(func_name, self.current_token.line)
                    self.proceed()
                    if self.actualpars():
                        temp = self.newtemp()
                        self.genquad("par", temp, "ret", "_")
                        self.genquad("call", func_name, "_", "_")
                        self.genquad(":=", temp, "_", target)
                        return True
                else:
                    expr_result = self.expression(target)
                    if expr_result is not False:
                        if expr_result != target:
                            self.genquad(":=", expr_result, "_", target)
                        return True
            return False
        return False

    def statement(self):
        return self.assignment_stat() or self.if_stat() or self.while_stat() or self.do_stat() or self.for_stat() or self.input_stat() or self.print_stat() or self.call_stat()

    def elsepart(self):
        if self.match(["αλλιώς"]):
            return self.sequence()
        return True

    def for_stat(self):
        if self.match(["για"]):
            loop_var = self.current_token.value
            self.proceed()

            if not self.match(TOKENS_SET):
                print('Expected ":="')
                raise SystemExit()

            start_val = self.expression()
            if not start_val:
                print("Expected start value")
                raise SystemExit()
            self.genquad(":=", start_val, "_", loop_var)

            loop_start = self.nextquad()

            if not self.match(["έως"]):
                print('Expected "έως"')
                raise SystemExit()

            end_val = self.expression()
            if not end_val:
                print("Expected end value")
                raise SystemExit()

            step_val = self.step()
            if step_val == True:
                step_val = "1"

            self.genquad(">", step_val, "0", self.nextquad() + 30)
            self.genquad("<", step_val, "0", self.nextquad() + 40)
            self.genquad("=", step_val, "0", self.nextquad() + 50)

            exit_quads = []
            pos_case = self.nextquad()
            self.genquad("<=", loop_var, end_val, pos_case + 40)
            exit_quads.append(self.nextquad())
            self.genquad("jump", "_", "_", "_")

            neg_case = self.nextquad()
            self.genquad(">=", loop_var, end_val, neg_case + 20)
            exit_quads.append(self.nextquad())
            self.genquad("jump", "_", "_", "_")

            if not self.match(["επανάλαβε"]):
                print('Expected "επανάλαβε"')
                raise SystemExit()

            self.sequence()

            temp_step = self.newtemp()
            self.genquad("+", loop_var, step_val, temp_step)
            self.genquad(":=", temp_step, "_", loop_var)

            self.genquad("jump", "_", "_", loop_start)

            self.backpatch(exit_quads, self.nextquad())

            if not self.match(["για_τέλος"]):
                print('Expected "για_τέλος"')
                raise SystemExit()

            return True
        return False

    def do_stat(self):
        if self.match(["επανάλαβε"]):
            loop = self.nextquad()
            if self.sequence():
                if self.match(["μέχρι"]):
                    q_true, q_false = self.condition()
                    self.backpatch(q_true, loop)
                    self.backpatch(q_false, self.nextquad())
                    if self.quad_list[-2][1].op == ">":
                        self.quad_list[-2][1].op = "<="
                    elif self.quad_list[-2][1].op == "<":
                        self.quad_list[-2][1].op = ">="
                    elif self.quad_list[-2][1].op == "<=":
                        self.quad_list[-2][1].op = ">"
                    elif self.quad_list[-2][1].op == ">=":
                        self.quad_list[-2][1].op = "<"
                    elif self.quad_list[-2][1].op == "=":
                        self.quad_list[-2][1].op = "<>"
                    elif self.quad_list[-2][1].op == "<>":
                        self.quad_list[-2][1].op = "="
                    return True
                else:
                    print(f'Expected "μέχρι", got {self.current_token}')
                    raise SystemExit

    def while_stat(self):
        if self.match(["όσο"]):
            cond_start = self.nextquad()

            q_true, q_false = self.condition()

            self.backpatch(q_false, self.nextquad())
            exit_quad = self.nextquad()
            self.genquad("jump", "_", "_", "_")
            self.backpatch(q_true, self.nextquad())

            if not self.match(["επανάλαβε"]):
                print('Expected "επανάλαβε"')
                raise SystemExit()

            self.sequence()

            self.genquad("jump", "_", "_", cond_start)

            self.backpatch([exit_quad], self.nextquad())

            if not self.match(["όσο_τέλος"]):
                print('Expected "όσο_τέλος"')
                raise SystemExit()

            return True
        return False

    def if_stat(self):
        if self.match(["εάν"]):
            q_true, q_false = self.condition()

            self.backpatch(q_false, self.nextquad())
            false_jump = self.nextquad()
            self.genquad("jump", "_", "_", "_")
            self.backpatch(q_true, self.nextquad())

            if not self.match(["τότε"]):
                print('Expected "τότε"')
                raise SystemExit()

            self.sequence()

            else_jump = None
            if self.match(["αλλιώς"]):
                else_jump = self.nextquad()
                self.genquad("jump", "_", "_", "_")

                self.backpatch([false_jump], self.nextquad())

                self.sequence()

                self.backpatch([else_jump], self.nextquad())
            else:
                self.backpatch([false_jump], self.nextquad())

            if not self.match(["εάν_τέλος"]):
                print('Expected "εάν_τέλος"')
                raise SystemExit()

            return True
        return False

    def varlist(self):
        if self.current_token and self.current_token.type == "ID":
            self.proceed()
            while self.match([","]):
                if not self.current_token or self.current_token.type != "ID":
                    print(f'Expected id, got {self.current_token}')
                    raise SystemExit
                self.proceed()
            return True
        else:
            return False

    def proc(self):
        if not self.match(["διαδικασία"]):
            return False

        blockname = self.tokens[self.pos].value
        func_entity = Entity(blockname, "διαδικασία")
        self.input_values.append([func_entity.name, []])
        self.genquad("begin_block", blockname, "_", "_")
        func_entity.startQuad = self.quad_list[-1][0]
        self.current_scope.add_entity(func_entity)
        new_scope = Scope(self.current_scope.nesting_level + 1, self.current_scope)
        self.scopes.append(new_scope)
        self.current_scope = new_scope
        self.current_function = func_entity
        self.current_scope.frame_offset = 8

        if self.current_token and self.current_token.type == "ID":
            self.proceed()
            if self.match(["("]) and self.formalparlist() and self.match([")"]):
                self.current_scope.frame_offset += 4
                if self.procblock(blockname):
                    return True
            else:
                print(f'Expected parenthesis, got {self.current_token}')
                raise SystemExit()
        else:
            print(f'Expected id, got {self.current_token}')
            raise SystemExit()
        return False

    def formalparlist(self):
        if self.varlist():
            return True
        return True

    def procblock(self, blockname):
        if self.match(["διαπροσωπεία"]):
            if self.funcinput() and self.funcoutput() and self.declarations() and self.subprograms():
                if self.match(["αρχή_διαδικασίας"]) and self.sequence() and self.match(["τέλος_διαδικασίας"]):
                    self.genquad("end_block", blockname, "_", "_")
                    for i in self.input_values:
                        if i[1] == []:
                            for j in self.current_scope.entities:
                                if j.type == "παράμετρος" and j.parMode == "cv":
                                    i[1].append("in")
                                elif j.type == "παράμετρος" and j.parMode == "ref":
                                    i[1].append("inout")
                            break
                    self.exit_scope()
                    for k in self.input_values:
                        if self.current_scope.entities[-1].name == k[0]:
                            self.current_scope.entities[-1].inputValues = k[1]
                            break
                    return True
                else:
                    print(
                        f'Expected αρχή_διαδικασίας and τέλος_διαδικασίας to follow end of block, got {self.current_token}')
                    raise SystemExit
            else:
                print(f'Expected "διαπροσωπεία", got {self.current_token}')
                raise SystemExit()

    def funcinput(self):
        if self.match(["είσοδος"]):
            par_entity = Entity(self.tokens[self.pos].value, "παράμετρος")
            par_entity.parMode = "cv"
            self.current_scope.add_entity(par_entity)
            x = 1
            while self.tokens[self.pos + x].value == ",":
                self.genquad(":=", "0", "_", self.tokens[self.pos + x + 1].value)
                par_entity = Entity(self.tokens[self.pos + x + 1].value, "παράμετρος")
                par_entity.parMode = "cv"
                self.current_scope.add_entity(par_entity)
                x += 2
            if self.varlist():
                return True
            else:
                print(f'Expected variables, got {self.current_token}')
                raise SystemExit()
        return True

    def funcoutput(self):
        if self.match(["έξοδος"]):
            par_entity = Entity(self.tokens[self.pos].value, "παράμετρος")
            par_entity.parMode = "ref"
            self.current_scope.add_entity(par_entity)
            x = 1
            while self.tokens[self.pos + x].value == ",":
                self.genquad(":=", "0", "_", self.tokens[self.pos + 2].value)
                par_entity = Entity(self.tokens[self.pos].value, "παράμετρος")
                par_entity.parMode = "ref"
                self.current_scope.add_entity(par_entity)
                x += 2
            if self.varlist():
                return True
            else:
                print(f'Expected variables, got {self.current_token}')
                raise SystemExit()
        return True

    def sequence(self):
        if not self.statement():
            print(f'Expected a valid sequence, got {self.current_token}')
            raise SystemExit
        while True:
            if self.match([";"]):
                if self.statement():
                    continue
                else:
                    print(f'Expected a valid sequence, got {self.current_token}')
                    raise SystemExit
            else:
                break
        return True

    def funcblock(self, blockname):
        if self.match(["διαπροσωπεία"]):
            if (self.funcinput() and self.funcoutput() and self.declarations() and self.subprograms()):
                if (self.match(["αρχή_συνάρτησης"]) and self.sequence()):
                    self.genquad("retv", f"T_{self.temp_count}", "_", "_")

                    if self.match(["τέλος_συνάρτησης"]):
                        self.genquad("end_block", blockname, "_", "_")
                        for i in self.input_values:
                            if i[1] == []:
                                for j in self.current_scope.entities:
                                    if j.type == "παράμετρος" and j.parMode == "cv":
                                        i[1].append("in")
                                    elif j.type == "παράμετρος" and j.parMode == "ref":
                                        i[1].append("inout")
                                break
                        self.exit_scope()
                        for k in self.input_values:
                            if self.current_scope.entities[-1].name == k[0]:
                                self.current_scope.entities[-1].inputValues = k[1]
                                break
                        return True

    def func(self):
        if not self.match(["συνάρτηση"]):
            return False

        blockname = self.tokens[self.pos].value
        func_entity = Entity(blockname, "συνάρτηση")
        self.input_values.append([func_entity.name, []])
        self.genquad("begin_block", blockname, "_", "_")
        func_entity.startQuad = self.quad_list[-1][0]
        self.current_scope.add_entity(func_entity)
        new_scope = Scope(self.current_scope.nesting_level + 1, self.current_scope)
        self.scopes.append(new_scope)
        self.current_scope = new_scope
        self.current_function = func_entity
        self.current_scope.frame_offset = 8
        if self.current_token and self.current_token.type == "ID":
            self.proceed()
            if self.match(["("]) and self.formalparlist() and self.match([")"]):
                self.current_scope.frame_offset += 4
                if self.funcblock(blockname):
                    return True
            else:
                print(f'Expected parenthesis, got {self.current_token}')
                raise SystemExit()
        else:
            print(f'Expected id, got {self.current_token}')
            raise SystemExit()
        return False

    def write_scope_to_file(self, scope, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"\nScope Level: {scope.nesting_level}\n")
            if scope.enclosing_scope:
                f.write(f"Enclosing Scope: Level {scope.enclosing_scope.nesting_level}\n")
            else:
                f.write("Enclosing Scope: None (Global)\n")
            f.write(f"Frame Length: {scope.frame_offset} bytes\n")

            f.write("\nEntities:\n")
            for entity in scope.entities:
                f.write(f"  {entity}\n")

            f.write("-" * 50 + "\n")

    def write_quads_to_file(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("Generated Quads:\n")
            for quad in self.quad_list:
                f.write(f"{quad[0]}: ({quad[1].op}, {quad[1].x}, {quad[1].y}, {quad[1].z})\n")

    def subprograms(self):
        while self.func() or self.proc():
            continue
        return True

    def declarations(self):
        while self.match(["δήλωση"]):
            var_entity = Entity(self.tokens[self.pos].value, "μεταβλητή")
            self.current_scope.add_entity(var_entity)
            x = 1
            while self.tokens[self.pos + x].value == ",":
                var_entity = Entity(self.tokens[self.pos + x + 1].value, "μεταβλητή")
                self.current_scope.add_entity(var_entity)
                x += 2
            if not self.varlist():
                return False
        return True

    def programblock(self):
        if self.declarations() and self.subprograms() and self.match(["αρχή_προγράμματος"]):
            self.genquad("begin_block", self.tokens[1].value, "_", "_")
            if self.sequence() and self.match(["τέλος_προγράμματος"]) and self.pos == len(self.tokens):
                self.genquad("halt", "_", "_", "_")
                self.genquad("end_block", self.tokens[1].value, "_", "_")
                self.exit_scope()
                return True
        else:
            print(
                f'Expected αρχή_προγράμματος and τέλος_προγράμματος to follow end of block, or ";", got {self.current_token}')
            raise SystemExit()

    def program(self):
        if self.match(["πρόγραμμα"]):
            if self.current_token and self.current_token.type == "ID":
                self.proceed()
                return self.programblock()
            else:
                print(f'Expected id, got {self.current_token}')
                raise SystemExit()
        else:
            print(f'Expected "πρόγραμμα", got {self.current_token}')
            raise SystemExit()

    def parse(self):
        if self.program():
            print("Parsing successful")
        else:
            print("Parsing failed")

    def returnQuads(self):
        return self.quad_list


class Ripes_File:
    def __init__(self, quads):
        self.quads = quads
        self.var_map = dict()
        self.assembly = []
        self.text_section = []

    def translate(self):
        self.collect_variables()
        self.text_section.append(".data")
        self.text_section.append(".text")
        self.text_section.append(f"j L{self.quads[-1][1].x}")
        for addr, quad in self.quads:
            self.text_section.append(f"\nL{addr}:")
            self.text_section.append(f"# ({quad.op}, {quad.x}, {quad.y}, {quad.z})")
            self.translate_quad(quad)
        return self.text_section

    def collect_variables(self):
        with open("symbol_table.sym", 'r', encoding='utf-8') as s:
            for line in s:
                if line.strip().startswith("Entity("):
                    name_part = line.split("name='")[1].split("'")[0]
                    if line.split("type=")[1].split(",")[0] == "συνάρτηση" or line.split("type=")[1].split(",")[
                        0] == "διαδικασία":
                        continue
                    else:
                        offset_part = line.split("offset=")[1].split(",")[0]
                        offset_part = offset_part.split(")")[0]

                    self.var_map[name_part] = int(offset_part)

    def get_offset(self, var):
        return self.var_map[var]

    def load(self, var, reg):
        if var.isdigit():
            self.text_section.append(f"li {reg}, {var}")
        elif var in self.var_map:
            offset = self.get_offset(var)
            self.text_section.append(f"lw {reg}, -{offset}(sp)")

    def store(self, reg, var):
        self.text_section.append(f"sw {reg}, -{self.get_offset(var)}(sp)")

    def translate_quad(self, quad):
        op, x, y, z = quad.op, quad.x, quad.y, quad.z

        if op == ":=":
            self.load(x, "t0")
            self.store("t0", z)

        elif op in ["+", "-", "*", "/"]:
            self.load(x, "t0")
            self.load(y, "t1")
            if op == "+":
                self.text_section.append("add t2, t0, t1")
            elif op == "-":
                self.text_section.append("sub t2, t0, t1")
            elif op == "*":
                self.text_section.append("mul t2, t0, t1")
            elif op == "/":
                self.text_section.append("div t2, t0, t1")
            self.store("t2", z)

        elif op == "out":
            self.load(x, "a0")
            self.text_section.append("li a7, 1")
            self.text_section.append("ecall")
            self.text_section.append("li a0, 10")
            self.text_section.append("li a7, 11")
            self.text_section.append("ecall")

        elif op == "jump":
            if z != "_":
                self.text_section.append(f"    j L{z}")

        elif op in ["<", "<=", ">", ">=", "=", "<>"]:
            self.load(x, "t0")
            self.load(y, "t1")
            label_true = f"L{z}"
            if op == "<":
                self.text_section.append(f"blt t0, t1, {label_true}")
            elif op == "<=":
                self.text_section.append(f"ble t0, t1, {label_true}")
            elif op == ">":
                self.text_section.append(f"bgt t0, t1, {label_true}")
            elif op == ">=":
                self.text_section.append(f"bge t0, t1, {label_true}")
            elif op == "=":
                self.text_section.append(f"beq t0, t1, {label_true}")
            elif op == "<>":
                self.text_section.append(f"bne t0, t1, {label_true}")

        elif op == "begin_block":
            self.text_section.append(f"L{quad.x}:")
            self.text_section.append("sw ra, 0(sp)")
            self.text_section.append("addi sp, sp, -4")

        elif op == "end_block":
            self.text_section.append("addi sp, sp, 4")
            self.text_section.append("lw ra, 0(sp)")
            self.text_section.append("jr ra")

        elif op == "halt":
            self.text_section.append("li a0,0")
            self.text_section.append("li a7,10")
            self.text_section.append("ecall")

        elif op == "in":
            self.text_section.append("li a7, 5")
            self.text_section.append("ecall")
            self.text_section.append(f"sw a0, -{self.get_offset(x)}(sp)")

import os

def run():
    filename = input("Enter the .gr file path: ")

    int_filename = "intermediate_code.int"
    asm_filename = "final_code.s"

    try:
        with open(filename, 'r', encoding='utf-8') as file:
            text = file.read()

        print(f"Files will be written in the directory: {os.getcwd()}")

        lexer = Lexer(text)
        tokens = lexer.get_token()

        analyzer = SyntaxAnalyzer(tokens)
        analyzer.parse()

        analyzer.write_quads_to_file(int_filename)

        translator = Ripes_File(analyzer.returnQuads())
        assembly = translator.translate()

        with open(asm_filename, 'w', encoding='utf-8') as f:
            f.write("\n".join(assembly))

        print(f"RISC-V assembly written to {asm_filename}")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    run()