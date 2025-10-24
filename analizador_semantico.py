
class AnalizadorSemantico:
    def __init__(self, raiz_arbol):
        self.raiz = raiz_arbol
        self.conteo = {
            "variables": set(),  
            "funciones": set(),
            "operadores": [],
            "simbolos": []
        }

    def analizar(self):
        """
        Inicia el análisis (recorrido) del árbol de derivación.
        """
        if self.raiz:
            self._recorrer_arbol(self.raiz)
        
        return {
            "total_variables": len(self.conteo["variables"]),
            "lista_variables": self.conteo["variables"],
            "total_funciones": len(self.conteo["funciones"]),
            "lista_funciones": self.conteo["funciones"],
            "total_operadores": len(self.conteo["operadores"]),
            "total_simbolos": len(self.conteo["simbolos"])
        }

    def _recorrer_arbol(self, nodo):
        """
        Función recursiva para caminar por el árbol (Pre-orden).
        """
        if not nodo:
            return

        
        if nodo.es_terminal:
            valor = nodo.valor
            if valor.startswith("OP_ARITH") or valor.startswith("OP_REL"):
                self.conteo["operadores"].append(valor)
            elif valor.startswith("SEMICOLON") or valor.startswith("LBRACE") or \
                 valor.startswith("RBRACE") or valor.startswith("LPAREN") or \
                 valor.startswith("RPAREN") or valor.startswith("COMMA") or \
                 valor.startswith("ASSIGN"):
                self.conteo["simbolos"].append(valor)
            
        else:
            if nodo.valor == "Member" and len(nodo.hijos) >= 3:
                id_nodo = nodo.hijos[1]
                member_rest_nodo = nodo.hijos[2]
                
                if member_rest_nodo.hijos and member_rest_nodo.hijos[0].valor == "LPAREN":
                    func_id_hoja = self._encontrar_primer_id(id_nodo)
                    if func_id_hoja:
                        self.conteo["funciones"].add(func_id_hoja)
            
            if nodo.valor == "Member" and len(nodo.hijos) >= 3:
                id_nodo = nodo.hijos[1]
                member_rest_nodo = nodo.hijos[2]
                
                if member_rest_nodo.hijos and member_rest_nodo.hijos[0].valor == "SEMICOLON":
                    var_id_hoja = self._encontrar_primer_id(id_nodo)
                    if var_id_hoja:
                        self.conteo["variables"].add(var_id_hoja)

            if nodo.valor == "Stmt" and len(nodo.hijos) >= 3 and nodo.hijos[0].valor == "Type":
                id_nodo = nodo.hijos[1]
                var_id_hoja = self._encontrar_primer_id(id_nodo)
                if var_id_hoja:
                    self.conteo["variables"].add(var_id_hoja)
            
            if nodo.valor == "Param" and len(nodo.hijos) >= 2:
                id_nodo = nodo.hijos[1]
                param_id_hoja = self._encontrar_primer_id(id_nodo)
                if param_id_hoja:
                    self.conteo["variables"].add(param_id_hoja)


        for hijo in nodo.hijos:
            self._recorrer_arbol(hijo)

    def _encontrar_primer_id(self, nodo_id):
        """
        Función de ayuda para extraer el valor de un nodo ID.
        """
        if not nodo_id or nodo_id.valor != "ID" or not nodo_id.hijos:
            return None
        
        hoja_valor = nodo_id.hijos[0].valor
        
        try:
            return hoja_valor.split("'")[1]
        except:
            return None 