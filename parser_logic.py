class Node:
    def __init__(self, name, children=None):
        self.name = name
        self.children = children if children else []

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos]

    def eat(self, token_type):
        if self.current_token.type == token_type:
            token_consumed = self.current_token
            self.pos += 1
            if self.pos < len(self.tokens): self.current_token = self.tokens[self.pos]
            return token_consumed
        else:
            raise Exception(f"Syntax Error: Expected {token_type} but found '{self.current_token.value}' at line {self.current_token.line}")

    def parse_program(self):
        node = Node("Program")
        node.children.append(Node(self.eat('KEYWORD_BEGIN').value))
        node.children.append(self.parse_stmt_list())
        node.children.append(Node(self.eat('KEYWORD_END').value))
        
        if self.current_token.type != 'EOF':
            raise Exception(f"Syntax Error: Unexpected tokens after program end at line {self.current_token.line}")
            
        return node

    def parse_stmt_list(self):
        node = Node("StatementList")
        stop = ['KEYWORD_END', 'KEYWORD_ENDIF', 'KEYWORD_ELSE', 'KEYWORD_ENDWHILE', 'EOF']
        if self.current_token.type not in stop:
            node.children.append(self.parse_stmt())
            node.children.append(Node(self.eat('SEMICOLON').value))
            node.children.append(self.parse_stmt_list())
        return node

    def parse_stmt(self):
        t = self.current_token.type
        if t in ['KEYWORD_INT', 'KEYWORD_FLOAT', 'KEYWORD_STRING']: 
            return self.parse_decl()
        elif t == 'IDENTIFIER':
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1].type == 'ASSIGN': 
                return self.parse_assign()
            else: 
                return self.parse_method_call()
        elif t == 'KEYWORD_IF': 
            return self.parse_cond()
        elif t == 'KEYWORD_WHILE': 
            return self.parse_loop()
        elif t == 'KEYWORD_FUNC': 
            return self.parse_method_decl()
        elif t == 'KEYWORD_RETURN':
            return self.parse_return()
        else: 
            raise Exception(f"Unknown Statement at line {self.current_token.line}")

    def parse_return(self):
        node = Node("ReturnStatement")
        node.children.append(Node(self.eat('KEYWORD_RETURN').value))
        node.children.append(self.parse_expr())
        return node

    def parse_method_decl(self):
        node = Node("FunctionDeclaration")
        self.eat('KEYWORD_FUNC')
        node.children.append(Node(self.eat('IDENTIFIER').value))
        self.eat('LPAREN')
        node.children.append(self.parse_params())
        self.eat('RPAREN')
        node.children.append(Node(self.eat('KEYWORD_BEGIN').value))
        node.children.append(self.parse_stmt_list())
        node.children.append(Node(self.eat('KEYWORD_END').value))
        return node

    def parse_params(self):
        node = Node("Params")
        if self.current_token.type in ['KEYWORD_INT', 'KEYWORD_FLOAT', 'KEYWORD_STRING']:
            node.children.append(Node(self.eat(self.current_token.type).value))
            node.children.append(Node(self.eat('IDENTIFIER').value))
            node.children.append(self.parse_params_tail())
        return node

    def parse_params_tail(self):
        node = Node("ParamsTail")
        if self.current_token.type == 'COMMA':
            self.eat('COMMA')
            if self.current_token.type in ['KEYWORD_INT', 'KEYWORD_FLOAT', 'KEYWORD_STRING']:
                node.children.append(Node(self.eat(self.current_token.type).value))
                node.children.append(Node(self.eat('IDENTIFIER').value))
                node.children.append(self.parse_params_tail())
            else:
                raise Exception(f"Syntax Error: Expected Type after ',' at line {self.current_token.line}")
        return node

    def parse_method_call(self):
        node = Node("MethodCall")
        node.children.append(Node(self.eat('IDENTIFIER').value))
        self.eat('LPAREN')
        node.children.append(self.parse_args())
        self.eat('RPAREN')
        return node

    def parse_args(self):
        node = Node("Args")
        if self.current_token.type != 'RPAREN':
            node.children.append(self.parse_expr())
            node.children.append(self.parse_args_tail())
        return node

    def parse_args_tail(self):
        node = Node("ArgsTail")
        if self.current_token.type == 'COMMA':
            self.eat('COMMA')
            node.children.append(self.parse_expr())
            node.children.append(self.parse_args_tail())
        return node

    def parse_decl(self):
        node = Node("Declaration")
        node.children.append(Node(self.eat(self.current_token.type).value))
        node.children.append(Node(self.eat('IDENTIFIER').value))
        if self.current_token.type == 'ASSIGN':
            self.eat('ASSIGN')
            node.children.append(self.parse_expr())
        return node

    def parse_assign(self):
        node = Node("Assignment")
        node.children.append(Node(self.eat('IDENTIFIER').value))
        self.eat('ASSIGN')
        node.children.append(self.parse_expr())
        return node

    def parse_expr(self):
        node = Node("Expression")
        node.children.append(self.parse_term())
        while self.current_token.type in ['PLUS', 'MINUS']:
            op = Node(self.eat(self.current_token.type).value)
            op.children.append(self.parse_term())
            node.children.append(op)
        return node

    def parse_term(self):
        node = Node("Term")
        node.children.append(self.parse_factor())
        while self.current_token.type in ['MUL', 'DIV']:
            op = Node(self.eat(self.current_token.type).value)
            op.children.append(self.parse_factor())
            node.children.append(op)
        return node

    def parse_factor(self):
        t = self.current_token
        if t.type == 'LPAREN':
            self.eat('LPAREN'); n = self.parse_expr(); self.eat('RPAREN'); return n
        elif t.type == 'NUMBER': return Node(self.eat('NUMBER').value)
        elif t.type == 'IDENTIFIER':
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1].type == 'LPAREN':
                return self.parse_method_call()
            return Node(self.eat('IDENTIFIER').value)
        else: raise Exception(f"Expected Number or ID at line {t.line}")

    def parse_cond(self):
        node = Node("IfStatement")
        self.eat('KEYWORD_IF')
        self.eat('LPAREN'); node.children.append(self.parse_comparison()); self.eat('RPAREN')
        self.eat('KEYWORD_THEN')
        node.children.append(self.parse_stmt_list())
        if self.current_token.type == 'KEYWORD_ELSE':
            self.eat('KEYWORD_ELSE')
            node.children.append(self.parse_stmt_list())
        self.eat('KEYWORD_ENDIF')
        return node

    def parse_loop(self):
        node = Node("WhileLoop")
        self.eat('KEYWORD_WHILE')
        self.eat('LPAREN'); node.children.append(self.parse_comparison()); self.eat('RPAREN')
        self.eat('KEYWORD_DO')
        node.children.append(self.parse_stmt_list())
        self.eat('KEYWORD_ENDWHILE')
        return node

    def parse_comparison(self):
        node = Node("Comparison")
        node.children.append(self.parse_expr())
        
        op_type = self.current_token.type
        
        relational_operators = ['GT', 'LT', 'GE', 'LE', 'EQ', 'NE']
        if op_type not in relational_operators:
            raise Exception(f"Syntax Error: Expected relational operator (>, <, >=, <=, ==, !=) but found '{self.current_token.value}' at line {self.current_token.line}")

        node.children.append(Node(self.eat(op_type).value))
        
        node.children.append(self.parse_expr())
        
        return node