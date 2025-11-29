import sqlite3
import pandas as pd

print("=== CONSULTAS SQL AVANZADAS ===")

# Conectar a la base de datos
conexion = sqlite3.connect('data/ventas_asisya.db')

print("EJECUTANDO CONSULTAS DE ANÁLISIS...")

# 1. TOP 5 CLIENTES POR MONTO TOTAL
print("\n1.TOP 5 CLIENTES POR VENTAS:")
query_clientes = '''
SELECT 
    id_cliente,
    COUNT(*) as total_compras,
    SUM(monto_total) as monto_total,
    AVG(monto_total) as ticket_promedio
FROM ventas 
GROUP BY id_cliente 
ORDER BY monto_total DESC 
LIMIT 5
'''
df_clientes = pd.read_sql_query(query_clientes, conexion)
print(df_clientes.to_string(index=False))

# 2. VENTAS POR MES
print("\n2.VENTAS POR MES:")
query_mes = '''
SELECT 
    SUBSTR(fecha, 1, 7) as mes,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio
FROM ventas 
GROUP BY mes 
ORDER BY mes
'''
df_mes = pd.read_sql_query(query_mes, conexion)
print(df_mes.to_string(index=False))

# 3. PRODUCTOS MÁS VENDIDOS
print("\n3.PRODUCTOS MÁS VENDIDOS:")
query_productos = '''
SELECT 
    v.id_producto,
    p.nombre,
    p.categoria,
    SUM(v.cantidad) as total_unidades,
    SUM(v.monto_total) as ventas_totales
FROM ventas v
LEFT JOIN productos p ON v.id_producto = p.id_producto
GROUP BY v.id_producto, p.nombre, p.categoria
ORDER BY ventas_totales DESC
'''
df_productos = pd.read_sql_query(query_productos, conexion)
print(df_productos.to_string(index=False))

# 4. VENTAS POR CIUDAD
print("\n4.VENTAS POR CIUDAD:")
query_ciudad = '''
SELECT 
    ciudad,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio
FROM ventas 
GROUP BY ciudad 
ORDER BY ventas_totales DESC
'''
df_ciudad = pd.read_sql_query(query_ciudad, conexion)
print(df_ciudad.to_string(index=False))

# 5. VENDEDORES TOP
print("\n5.VENDEDORES TOP:")
query_vendedores = '''
SELECT 
    vendedor,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio
FROM ventas 
WHERE vendedor IS NOT NULL AND vendedor != ''
GROUP BY vendedor 
ORDER BY ventas_totales DESC
'''
df_vendedores = pd.read_sql_query(query_vendedores, conexion)
print(df_vendedores.to_string(index=False))

# 6. EFICIENCIA POR CANAL
print("\n6.EFICIENCIA POR CANAL:")
query_canal = '''
SELECT 
    canal,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio,
    SUM(monto_total) / COUNT(*) as eficiencia
FROM ventas 
GROUP BY canal 
ORDER BY ventas_totales DESC
'''
df_canal = pd.read_sql_query(query_canal, conexion)
print(df_canal.to_string(index=False))

# Guardar reporte completo
print("\GUARDANDO REPORTES...")

with open('docs/reporte_analitico.txt', 'w') as f:
    f.write("REPORTE ANALÍTICO COMPLETO - VENTAS ASISYA\n")
    f.write("==========================================\n\n")
    
    f.write("1. TOP 5 CLIENTES\n")
    f.write(df_clientes.to_string() + "\n\n")
    
    f.write("2. VENTAS POR MES\n") 
    f.write(df_mes.to_string() + "\n\n")
    
    f.write("3. PRODUCTOS MÁS VENDIDOS\n")
    f.write(df_productos.to_string() + "\n\n")
    
    f.write("4. VENTAS POR CIUDAD\n")
    f.write(df_ciudad.to_string() + "\n\n")
    
    f.write("5. VENDEDORES TOP\n")
    f.write(df_vendedores.to_string() + "\n\n")
    
    f.write("6. EFICIENCIA POR CANAL\n")
    f.write(df_canal.to_string() + "\n")

conexion.close()

print("CONSULTAS COMPLETADAS")
print("Reporte guardado en: docs/reporte_analitico.txt")