
EPSILON = "ε"


gramatica_factorizada = {
    'Prog': [['ClassDecl']],
    'ClassDecl': [['class', 'ID', 'LBRACE', 'MemberList', 'RBRACE']],
    'MemberList': [['Member', 'MemberList'], [EPSILON]],
    'Member': [['Type', 'ID', 'MemberRest']],
    'MemberRest': [['SEMICOLON'], ['LPAREN', 'ParamList', 'RPAREN', 'Block']],
    'Type': [['int'], ['double'],['void']],
    'ParamList': [['Param', 'ParamRest'], [EPSILON]],
    'ParamRest': [['COMMA', 'Param', 'ParamRest'], [EPSILON]],
    'Param': [['Type', 'ID']],
    'Block': [['LBRACE', 'StmtList', 'RBRACE']],
    'StmtList': [['Stmt', 'StmtList'], [EPSILON]],
    
    'Stmt': [
        ['Type', 'ID', 'SEMICOLON'], 
        ['ID', 'Assign', 'SEMICOLON'],  
        ['return', 'ReturnExpr', 'SEMICOLON']
    ],
    'Assign': [['ASSIGN', 'Expr']], 
    
    'ReturnExpr': [['Expr'], [EPSILON]],
    'Expr': [['Term', 'ExprP']],
    'ExprP': [['+', 'Term', 'ExprP'], ['-', 'Term', 'ExprP'], [EPSILON]],
    'Term': [['Factor', 'TermP']],
    'TermP': [['*', 'Factor', 'TermP'], ['/', 'Factor', 'TermP'], [EPSILON]],
    'Factor': [['ID', 'FactorRest'], ['NUMBER'], ['LPAREN', 'Expr', 'RPAREN']],
    'FactorRest': [['LPAREN', 'ArgList', 'RPAREN'], [EPSILON]],
    'ArgList': [['Expr', 'ArgRest'], [EPSILON]],
    'ArgRest': [['COMMA', 'Expr', 'ArgRest'], [EPSILON]],
}

def obtener_gramatica_para_builder():
    """
    Prepara la gramática para el TablaBuilder.
    Los terminales deben ser los valores literales ('class', '+')
    o los tipos de token del Lexer ('ID', 'NUMBER').
    """
    
   
    gramatica_builder = gramatica_factorizada.copy()
    
    
    return gramatica_builder