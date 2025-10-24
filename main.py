import os
from lexer import Lexer
from parser import Parser
from exportador import exportar_arbol_dot
from gramatica import obtener_gramatica_para_builder, EPSILON
from tabla_builder import TablaBuilder
from analizador_semantico import AnalizadorSemantico
from ast_builder import AstBuilder # <-- 1. IMPORTAR

script_dir = os.path.dirname(os.path.abspath(__file__))

#Probar sin errores:
archivo_fuente = 'programa.txt'

#Porbar con errores
#archivo_fuente = 'programa_error.txt' 

archivo_programa = os.path.join(script_dir, archivo_fuente)

ruta_tabla = os.path.join(script_dir, "tabla_transicion.txt")
ruta_errores = os.path.join(script_dir, "errores.txt")
ruta_arbol = os.path.join(script_dir, "arbol.dot")
ruta_ast = os.path.join(script_dir, "ast.dot")


errores_lexicos = []
tokens = []
constructor_tabla = None
codigo = ""
lineas_leidas = 0

try:
    with open(archivo_programa, 'r', encoding='utf-8') as f: 
        codigo = f.read()
    
    lineas_leidas = len(codigo.split('\n'))

    mi_lexer = Lexer(codigo)
    tokens, errores_lexicos = mi_lexer.tokenizar()
    
    if errores_lexicos:
        print("--- Errores Léxicos ---")
        for error in errores_lexicos:
            print(error)
    
    print("\n--- Tokens Detectados ---")
    for token in tokens:
        print(token)
    
    print("\nIniciando construcción de Tabla LL(1)...")
    gramatica = obtener_gramatica_para_builder()
    constructor_tabla = TablaBuilder(gramatica)
    
    if constructor_tabla.conflictos:
        print("\n--- CONFLICTOS LL(1) DETECTADOS ---")
        for conf in constructor_tabla.conflictos:
            print(conf)
    else:
        print("--- Gramática es LL(1). Sin conflictos. ---")
    
    constructor_tabla.exportar_tabla(ruta_tabla)
    

except FileNotFoundError:
    print(f"Error: No se encontró el archivo en la ruta: {archivo_programa}")
except Exception as e:
    print(f"Ocurrió un error inesperado: {e}")

if constructor_tabla and not constructor_tabla.conflictos:
    print("\nIniciando Análisis Sintáctico...")
    
    tabla_para_parser = constructor_tabla.tabla_ll1 
    tabla_final_parser = {}
    
    for nt, fila in tabla_para_parser.items():
        tabla_final_parser[nt] = {}
        for term, regla in fila.items():
            tabla_final_parser[nt][term] = None if regla == [EPSILON] else regla

    mi_parser = Parser(tokens, tabla_final_parser)
    arbol_derivacion, errores_sintacticos = mi_parser.parse()
    
    errores_totales = errores_lexicos + errores_sintacticos
    
    if errores_totales:
        print("\n--- Errores Detectados ---")
        for error in errores_totales:
            print(error)
        
        print(f"\n--- Escribiendo errores en '{ruta_errores}' ---")
        with open(ruta_errores, "w", encoding='utf-8') as f_err:
            f_err.write("--- Errores Léxicos Detectados ---\n")
            f_err.write("\n".join(errores_lexicos))
            f_err.write("\n\n--- Errores Sintácticos Detectados ---\n")
            f_err.write("\n".join(errores_sintacticos))

    if arbol_derivacion and not errores_totales:
        print("\nIniciando Análisis Semántico (Conteo)...")
        
        analizador = AnalizadorSemantico(arbol_derivacion)
        conteo = analizador.analizar()
        
        print("\n--- RESUMEN DEL ANÁLISIS ---")
        print(f"Total de Líneas Leídas:   {lineas_leidas}")
        print(f"Total de Funciones:       {conteo['total_funciones']}")
        print(f"  -> {conteo['lista_funciones']}")
        print(f"Total de Variables:       {conteo['total_variables']}")
        print(f"  -> {conteo['lista_variables']}")
        print(f"Total de Operadores:      {conteo['total_operadores']}")
        print(f"Total de Símbolos:        {conteo['total_simbolos']}")
        
        
        exportar_arbol_dot(arbol_derivacion, ruta_arbol)
        print(f"\n--- Árbol de derivación guardado en '{ruta_arbol}' ---")
        
        print("Construyendo Árbol de Sintaxis Abstracta (AST)...")
        constructor_ast = AstBuilder(arbol_derivacion)
        arbol_ast = constructor_ast.construir_ast()
        
        if arbol_ast:
            exportar_arbol_dot(arbol_ast, ruta_ast)
            print(f"--- Árbol AST guardado en '{ruta_ast}' ---")
        else:
            print("No se pudo generar el Árbol AST.")
    
    elif arbol_derivacion and errores_totales:
        print("\nSe detectaron errores, los árboles no se generarán (o estarán incompletos).")

elif not constructor_tabla:
    print("\nNo se pudo iniciar el análisis sintáctico porque el constructor de tabla falló.")
elif constructor_tabla.conflictos:
    print("\nNo se inicia el análisis sintáctico debido a conflictos LL(1) en la gramática.")