import re

class Token:
    def __init__(self, tipo, valor, linea, columna):
        self.tipo = tipo
        self.valor = valor
        self.linea = linea
        self.columna = columna

    def __repr__(self):
        return f"Token({self.tipo}, '{self.valor}', L:{self.linea}, C:{self.columna})"

class Lexer:
    def __init__(self, codigo_fuente):
        self.codigo = codigo_fuente
        self.palabras_clave = {'class', 'int', 'double','void', 'return'}
        
       
        self.especificaciones = [
            ('COMMENT', r'/\*.*?\*/|//.*?$'),
            
            ('NEWLINE', r'\n'),
            
            ('SKIP',    r'[ \t]+'),
            
            ('NUMBER',  r'\d+'),
            
            ('ID',      r'[A-Za-z_][A-Za-z0-9_]*'),
            
            
            ('OP_REL',  r'==|<|>'),
            ('ASSIGN',  r'='),
            ('OP_ARITH',r'[+\-*/]'),
            ('SEMICOLON',r';'),
            ('COMMA',   r','),
            ('LBRACE',  r'\{'),
            ('RBRACE',  r'\}'),
            ('LPAREN',  r'\('),
            ('RPAREN',  r'\)'),
            
            ('MISMATCH',r'.'),
        ]
        
        
        self.master_regex = re.compile(
            '|'.join(f'(?P<{nombre}>{patron})' for nombre, patron in self.especificaciones),
            re.MULTILINE | re.DOTALL
        )

    def tokenizar(self):
        tokens_encontrados = []
        errores_lexicos = []
        
        linea_actual = 1
        columna_actual = 1
        
        for match in self.master_regex.finditer(self.codigo):
            tipo_token = match.lastgroup 
            valor_token = match.group()
            
            col_inicio_token = columna_actual 
            
            if tipo_token == 'ID' and valor_token in self.palabras_clave:
                tipo_token = 'KEYWORD' 
            
            if tipo_token not in ('COMMENT', 'SKIP', 'NEWLINE', 'MISMATCH'):
                tokens_encontrados.append(
                    Token(tipo_token, valor_token, linea_actual, col_inicio_token)
                )

            if tipo_token == 'NEWLINE':
                linea_actual += 1
                columna_actual = 1
            elif tipo_token == 'MISMATCH':
                error_msg = f"Error Léxico: Caracter ilegal '{valor_token}' en L:{linea_actual}, C:{col_inicio_token}"
                errores_lexicos.append(error_msg)
                columna_actual += 1 
            else:
                columna_actual += len(valor_token)
                
        
        tokens_encontrados.append(Token('EOF', '$', linea_actual, columna_actual))
        
        return tokens_encontrados, errores_lexicos