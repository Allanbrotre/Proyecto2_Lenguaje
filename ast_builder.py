
from parser import Nodo 

class AstBuilder:
    def __init__(self, arbol_derivacion):
        self.arbol_derivacion = arbol_derivacion
        
        
        self.NODOS_INUTILES = {
            'Prog', 'MemberList', 'StmtList', 'Expr', 'ExprP', 
            'Term', 'TermP', 'Factor', 'FactorRest', 'ReturnExpr',
            'ParamRest', 'ArgRest', 'ArgList'
        }
        
        
        self.NODOS_PUNTUACION = {
            'LBRACE', 'RBRACE', 'LPAREN', 'RPAREN', 
            'SEMICOLON', 'COMMA', 'ε'
        }

    def construir_ast(self):
        """Punto de entrada para construir el AST."""
        return self._transformar(self.arbol_derivacion)

    def _transformar(self, nodo):
        """
        Función recursiva que transforma el árbol de derivación en un AST.
        """
        if not nodo:
            return None

        if nodo.valor in self.NODOS_PUNTUACION:
            return None
        
        if nodo.es_terminal:
            if '(' in nodo.valor:
                valor_limpio = nodo.valor.split("'")[1]
                return Nodo(valor_limpio, es_terminal=True)
            return nodo 
       
        if nodo.valor in self.NODOS_INUTILES:
            hijos_transformados = []
            for hijo in nodo.hijos:
                hijo_ast = self._transformar(hijo)
                if hijo_ast:
                    if isinstance(hijo_ast, list):
                        hijos_transformados.extend(hijo_ast)
                    else:
                        hijos_transformados.append(hijo_ast)
            
            if len(hijos_transformados) == 1:
                return hijos_transformados[0]
            return hijos_transformados

        
        nombre_nodo_ast = nodo.valor.replace('Decl', '').replace('Rest', '')
        nodo_ast = Nodo(nombre_nodo_ast)

        for hijo in nodo.hijos:
            hijo_ast = self._transformar(hijo)
            if hijo_ast:
                if isinstance(hijo_ast, list):
                    nodo_ast.hijos.extend(hijo_ast)
                else:
                    nodo_ast.agregar_hijo(hijo_ast)
        
       
        if len(nodo_ast.hijos) == 1 and nodo_ast.valor != "Class":
             return nodo_ast.hijos[0]

        return nodo_ast