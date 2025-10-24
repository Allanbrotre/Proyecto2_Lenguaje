
def exportar_arbol_dot(raiz, nombre_archivo="arbol.dot"):
    """
    Genera un archivo .dot para Graphviz a partir del árbol de derivación.
    """
    contenido_dot = "digraph DerivacionTree {\n"
    contenido_dot += "  node [shape=box, style=rounded, fontname=\"Arial\"];\n"
    contenido_dot += "  edge [fontname=\"Arial\"];\n"
    
    contador = 0
    
    def atravesar(nodo, id_padre=None):
        nonlocal contador, contenido_dot
        
        id_actual = contador
        contador += 1
        
        label = nodo.valor.replace('"', '\\"') 
        if nodo.es_terminal:
            contenido_dot += f'  {id_actual} [label="{label}", shape=ellipse, style=filled, fillcolor=lightyellow];\n'
        else:
            contenido_dot += f'  {id_actual} [label="{label}"];\n'
        
        if id_padre is not None:
            contenido_dot += f'  {id_padre} -> {id_actual};\n'
        
        for hijo in nodo.hijos:
            atravesar(hijo, id_actual)

    atravesar(raiz)
    
    contenido_dot += "}\n"
    
    try:
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            f.write(contenido_dot)
        print(f"--- Árbol de derivación guardado en '{nombre_archivo}' ---")
    except Exception as e:
        print(f"Error al guardar el archivo .dot: {e}")