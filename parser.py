class Nodo:
    """Un nodo simple para el árbol de derivación."""
    def __init__(self, valor, es_terminal=False):
        self.valor = valor
        self.hijos = []
        self.es_terminal = es_terminal

    def agregar_hijo(self, nodo):
        self.hijos.append(nodo)

    def __repr__(self):
        return f"Nodo({self.valor})"

class Parser:
    def __init__(self, tokens, tabla_ll1):
        self.tokens = tokens
        self.posicion_token = 0
        self.errores = []
        self.simbolo_inicial = 'Prog' 
        self.tabla_ll1 = tabla_ll1 

    def parse(self):
        """Implementación del parser predictivo no recursivo."""
        
        pila_simbolos = ['EOF', self.simbolo_inicial]
        raiz = Nodo(self.simbolo_inicial)
        pila_nodos = [raiz] 
        
        while pila_simbolos:
            simbolo_cima = pila_simbolos.pop()
            
            if self.posicion_token >= len(self.tokens):
                self.reportar_error("Error Sintáctico: Se llegó al fin de archivo inesperadamente.", self.tokens[-1])
                break
                
            token_actual = self.tokens[self.posicion_token]
            nodo_actual = None
            if simbolo_cima != 'EOF':
                 nodo_actual = pila_nodos.pop()

           
            
            is_match = (simbolo_cima == token_actual.tipo) or \
                       (simbolo_cima == token_actual.valor)

            if is_match:
            
                if nodo_actual:
                    nodo_actual.agregar_hijo(Nodo(f"{token_actual.tipo} ('{token_actual.valor}')", es_terminal=True))
                self.posicion_token += 1
            
            elif simbolo_cima in self.tabla_ll1:
                
                tabla_fila = self.tabla_ll1.get(simbolo_cima, {})
                sentinel_error = "ERROR" 
                produccion = sentinel_error

                if token_actual.tipo in ('KEYWORD', 'OP_ARITH'):
                    produccion = tabla_fila.get(token_actual.valor, sentinel_error)

                if produccion is sentinel_error:
                    produccion = tabla_fila.get(token_actual.tipo, sentinel_error)
                
                
                if produccion is None:
                    if nodo_actual:
                        nodo_actual.agregar_hijo(Nodo("ε", es_terminal=True))
                
                elif produccion is not sentinel_error:
                    nodos_hijos = [Nodo(sim) for sim in produccion]
                    if nodo_actual:
                        for hijo in nodos_hijos:
                            nodo_actual.agregar_hijo(hijo)

                    for i in range(len(produccion) - 1, -1, -1):
                        pila_simbolos.append(produccion[i])
                        pila_nodos.append(nodos_hijos[i])
                
                else:
                    self.reportar_error(f"Error Sintáctico: Inesperado '{token_actual.valor}' ({token_actual.tipo}). No hay regla para '{simbolo_cima}'.", token_actual)
                    self.posicion_token += 1
            
            elif simbolo_cima == 'EOF' and token_actual.tipo == 'EOF':
                print("\n--- Análisis Sintáctico completado con éxito ---")
                return raiz, self.errores
            
            else:
                self.reportar_error(f"Error Sintáctico: Inesperado '{token_actual.valor}'. Pila: {simbolo_cima}", token_actual)
                if self.posicion_token < len(self.tokens) - 1:
                    self.posicion_token += 1
                else:
                    break
        
        return raiz, self.errores

    def reportar_error(self, mensaje, token):
        """Guarda un error detallado."""
        error_detallado = f"{mensaje} [Línea: {token.linea}, Col: {token.columna}]"
        if error_detallado not in self.errores:
            self.errores.append(error_detallado)