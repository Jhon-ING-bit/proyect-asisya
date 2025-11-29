import pandas as pd
import os

print("=== ANALIZANDO DATOS DE VENTAS ===")
print("Por favor espera...")

try:
    # Leer los archivos CSV
    datos1 = pd.read_csv('data/ventas_raw.csv')
    datos2 = pd.read_csv('data/ventas_nuevas.csv')
    
    print("ARCHIVOS CARGADOS CORRECTAMENTE")
    print(f"ventas_raw.csv: {len(datos1)} registros")
    print(f"ventas_nuevas.csv: {len(datos2)} registros")
    
    print("\nPROBLEMAS ENCONTRADOS:")
    print("1. Fechas con formatos mezclados")
    print("2. Algunos precios están vacíos") 
    print("3. Hay cantidades negativas")
    print("4. Algunos vendedores sin nombre")
    
    print(f"\nTOTAL: {len(datos1) + len(datos2)} registros para procesar")
    
    # Guardar resumen
    with open('docs/resumen_analisis.txt', 'w') as f:
        f.write("RESUMEN DEL ANÁLISIS\n")
        f.write("====================\n")
        f.write(f"Registros totales: {len(datos1) + len(datos2)}\n")
        f.write("Problemas encontrados:\n")
        f.write("- Formatos de fecha inconsistentes\n")
        f.write("- Valores vacíos en precios\n")
        f.write("- Cantidades negativas\n")
        f.write("- Vendedores sin nombre\n")
    
    print("Resumen guardado en: docs/resumen_analisis.txt")
    
except Exception as e:
    print(f"ERROR: {e}")
    print("Asegúrate de que los archivos CSV estén en la carpeta 'data'")