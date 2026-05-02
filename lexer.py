class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column
    def __repr__(self):
        return f"Token({self.type}, '{self.value}', Line: {self.line})"

class Lexer:
    def __init__(self, source_code):
        self.source = source_code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.keywords = {
            'BEGIN': 'KEYWORD_BEGIN', 'END': 'KEYWORD_END',
            'IF': 'KEYWORD_IF', 'THEN': 'KEYWORD_THEN', 'ELSE': 'KEYWORD_ELSE', 'ENDIF': 'KEYWORD_ENDIF',
            'WHILE': 'KEYWORD_WHILE', 'DO': 'KEYWORD_DO', 'ENDWHILE': 'KEYWORD_ENDWHILE',
            'FUNC': 'KEYWORD_FUNC', 'RETURN': 'KEYWORD_RETURN',
            'INT': 'KEYWORD_INT', 'FLOAT': 'KEYWORD_FLOAT', 'STRING': 'KEYWORD_STRING'
        }

    def get_tokens(self):
        self.source += " " # Add trailing space to ensure the last token (ID or NUM) is flushed
        tokens = []
        START, IN_ID, IN_NUM, IN_ASSIGN, IN_OPERATOR = 0, 1, 2, 3, 4
        
        state = START
        current_value = ""
        start_col = self.column

        while self.pos < len(self.source):
            char = self.source[self.pos]

            if state == START:
                if char.isspace():
                    if char == '\n':
                        self.line += 1
                        self.column = 1
                    else:
                        self.column += 1
                    self.pos += 1
                    continue
                
                start_col = self.column
                if char.isalpha():
                    state = IN_ID
                elif char.isdigit():
                    state = IN_NUM
                elif char == ':':
                    state = IN_ASSIGN
                elif char in "+-*/;(),><!=":
                    state = IN_OPERATOR
                else:
                    raise Exception(f"Lexical Error: Unrecognized character '{char}' at line {self.line}, column {self.column}")
                continue

            elif state == IN_ID:
                if char.isalnum() or char == '_':
                    current_value += char
                    self.pos += 1
                    self.column += 1
                else:
                    t_type = self.keywords.get(current_value.upper(), 'IDENTIFIER')
                    tokens.append(Token(t_type, current_value, self.line, start_col))
                    current_value = ""
                    state = START

            elif state == IN_NUM:
                if char.isdigit():
                    current_value += char
                    self.pos += 1
                    self.column += 1
                elif char == '.' and '.' not in current_value:
                    current_value += char
                    self.pos += 1
                    self.column += 1
                else:
                    tokens.append(Token('NUMBER', current_value, self.line, start_col))
                    current_value = ""
                    state = START

            elif state == IN_ASSIGN:
                current_value += char
                self.pos += 1
                self.column += 1
                if self.pos < len(self.source) and self.source[self.pos] == '=':
                    current_value += self.source[self.pos]
                    self.pos += 1
                    self.column += 1
                    tokens.append(Token('ASSIGN', current_value, self.line, start_col))
                else:
                    tokens.append(Token('SYMBOL', ':', self.line, start_col))
                current_value = ""
                state = START

            elif state == IN_OPERATOR:
                op = char
                self.pos += 1
                self.column += 1
                if self.pos < len(self.source):
                    next_c = self.source[self.pos]
                    if (op in "><!=") and next_c == "=":
                        op += next_c
                        self.pos += 1
                        self.column += 1
                
                types = {
                    '>': 'GT', '<': 'LT', '>=': 'GE', '<=': 'LE', '==': 'EQ', '!=': 'NE',
                    '+': 'PLUS', '-': 'MINUS', '*': 'MUL', '/': 'DIV', 
                    ';': 'SEMICOLON', ',': 'COMMA', '(': 'LPAREN', ')': 'RPAREN', '=': 'ASSIGN'
                }
                tokens.append(Token(types.get(op, 'SYMBOL'), op, self.line, start_col))
                state = START

        tokens.append(Token('EOF', 'EOF', self.line, self.column))
        return tokens