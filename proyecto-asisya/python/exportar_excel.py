import sqlite3
import pandas as pd
from datetime import datetime

print("=== EXPORTANDO DATOS PARA POWER BI ===")

# Conectar a la base de datos
conexion = sqlite3.connect('data/ventas_asisya.db')

# Exportar diferentes tablas para Power BI
print("Exportando tablas...")

# 1. Ventas detalladas
ventas_df = pd.read_sql_query('''
SELECT 
    v.*,
    p.nombre as producto_nombre,
    p.categoria as producto_categoria,
    CASE 
        WHEN v.canal = 'Online' THEN 'Digital'
        WHEN v.canal = 'Tienda' THEN 'Físico' 
        ELSE 'Marketplace'
    END as tipo_venta
FROM ventas v
LEFT JOIN productos p ON v.id_producto = p.id_producto
''', conexion)

# 2. Resumen por mes
resumen_mes = pd.read_sql_query('''
SELECT 
    SUBSTR(fecha, 1, 7) as mes,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio,
    SUM(cantidad) as total_unidades
FROM ventas 
GROUP BY mes
''', conexion)

# 3. Top productos
top_productos = pd.read_sql_query('''
SELECT 
    p.nombre,
    p.categoria,
    SUM(v.cantidad) as unidades_vendidas,
    SUM(v.monto_total) as ventas_totales
FROM ventas v
LEFT JOIN productos p ON v.id_producto = p.id_producto
GROUP BY p.nombre, p.categoria
ORDER BY ventas_totales DESC
''', conexion)

# 4. Por ciudad y canal
ciudad_canal = pd.read_sql_query('''
SELECT 
    ciudad,
    canal,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales
FROM ventas 
GROUP BY ciudad, canal
''', conexion)

# Guardar en Excel (Power BI puede leer esto)
with pd.ExcelWriter('data/datos_powerbi.xlsx') as writer:
    ventas_df.to_excel(writer, sheet_name='Ventas_Detalladas', index=False)
    resumen_mes.to_excel(writer, sheet_name='Resumen_Mensual', index=False)
    top_productos.to_excel(writer, sheet_name='Top_Productos', index=False)
    ciudad_canal.to_excel(writer, sheet_name='Ciudad_Canal', index=False)

conexion.close()

print("DATOS EXPORTADOS PARA POWER BI")
print("Archivo creado: data/datos_powerbi.xlsx")
print("\nINSTRUCCIONES PARA POWER BI:")
print("1. Abre Power BI Desktop")
print("2. Click en 'Obtener datos' → Excel")
print("3. Selecciona: data/datos_powerbi.xlsx")