import json

EPSILON = "ε"

class TablaBuilder:
    def __init__(self, gramatica):
        self.gramatica = gramatica
        self.no_terminales = set(gramatica.keys())
        self.terminales = self._encontrar_terminales()
        self.first_sets = {nt: set() for nt in self.no_terminales}
        self.follow_sets = {nt: set() for nt in self.no_terminales}
        
        self.follow_sets[list(gramatica.keys())[0]].add('EOF')

        self._compute_first_sets()
        self._compute_follow_sets()

        self.tabla_ll1, self.conflictos = self._build_ll1_table()

    def _encontrar_terminales(self):
        """Encuentra todos los terminales en la gramática."""
        terminales = set()
        for producciones in self.gramatica.values():
            for regla in producciones:
                for simbolo in regla:
                    if simbolo not in self.no_terminales and simbolo != EPSILON:
                        terminales.add(simbolo)
        terminales.add('EOF') 
        return terminales

    def _compute_first_sets(self):
        """Calcula los conjuntos FIRST para todos los no-terminales."""
        while True:
            updated = False
            for nt in self.no_terminales:
                for produccion in self.gramatica[nt]:
                    first_de_produccion = self._first(produccion)
                    if not first_de_produccion.issubset(self.first_sets[nt]):
                        self.first_sets[nt].update(first_de_produccion)
                        updated = True
            if not updated:
                break

    def _first(self, simbolos):
        """Calcula el conjunto FIRST para una secuencia de símbolos."""
        if not simbolos:
            return {EPSILON}

        simbolo = simbolos[0]
        if simbolo == EPSILON:
            return {EPSILON}
        if simbolo in self.terminales:
            return {simbolo}
        if simbolo in self.no_terminales:
            first_nt = self.first_sets[simbolo]
            if EPSILON in first_nt:
                if len(simbolos) > 1:
                    
                    return (first_nt - {EPSILON}).union(self._first(simbolos[1:]))
                else:
                    return first_nt
            else:
                return first_nt
        return set()

    def _compute_follow_sets(self):
        """Calcula los conjuntos FOLLOW para todos los no-terminales."""
        while True:
            updated = False
            for nt in self.no_terminales:
                for produccion_nt, producciones in self.gramatica.items():
                    for regla in producciones:
                        for i, simbolo in enumerate(regla):
                            if simbolo == nt:
                                if i < len(regla) - 1:
                                    beta = regla[i+1:]
                                    first_beta = self._first(beta)
                                    if EPSILON in first_beta:
                                        
                                        if not self.follow_sets[produccion_nt].issubset(self.follow_sets[nt]):
                                            self.follow_sets[nt].update(self.follow_sets[produccion_nt])
                                            updated = True
                                        self.follow_sets[nt].update(first_beta - {EPSILON})
                                    else:
                                        if not first_beta.issubset(self.follow_sets[nt]):
                                            self.follow_sets[nt].update(first_beta)
                                            updated = True
                                else:
                                    if not self.follow_sets[produccion_nt].issubset(self.follow_sets[nt]):
                                        self.follow_sets[nt].update(self.follow_sets[produccion_nt])
                                        updated = True
            if not updated:
                break

    def _build_ll1_table(self):
        """Construye la tabla LL(1) usando FIRST y FOLLOW."""
        tabla = {nt: {} for nt in self.no_terminales}
        conflictos = []

        for nt, producciones in self.gramatica.items():
            for regla in producciones:
                first_regla = self._first(regla)
                
                for terminal in first_regla - {EPSILON}:
                    if terminal in tabla[nt]:
                        msg = f"Conflicto LL(1) en [{nt}, {terminal}]: Regla '{tabla[nt][terminal]}' vs '{regla}'"
                        conflictos.append(msg)
                    tabla[nt][terminal] = regla
                
                if EPSILON in first_regla:
                    for terminal in self.follow_sets[nt]:
                        if terminal in tabla[nt]:
                             msg = f"Conflicto LL(1) (FIRST/FOLLOW) en [{nt}, {terminal}]: Regla '{tabla[nt][terminal]}' vs 'ε'"
                             conflictos.append(msg)
                        tabla[nt][terminal] = [EPSILON] 

        return tabla, conflictos

    def exportar_tabla(self, nombre_archivo="tabla_transicion.txt"):
        """Exporta la tabla LL(1) a un archivo de texto[cite: 16]."""
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            f.write("--- Tabla de Transición LL(1) Generada ---\n\n")
            if self.conflictos:
                f.write("¡¡¡ CONFLICTOS DETECTADOS !!!\n")
                for conf in self.conflictos:
                    f.write(f"- {conf}\n")
                f.write("\n--- TABLA (PUEDE SER INCORRECTA) ---\n")
            
            
            tabla_exportable = {}
            for nt, fila in self.tabla_ll1.items():
                tabla_exportable[nt] = {}
                for term, regla in fila.items():
                    tabla_exportable[nt][term] = None if regla == [EPSILON] else regla
            
            f.write(json.dumps(tabla_exportable, indent=2))
        print(f"--- Tabla de transición guardada en '{nombre_archivo}' ---")