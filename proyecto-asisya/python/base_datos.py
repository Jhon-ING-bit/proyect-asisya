import sqlite3
import pandas as pd
import os

print("=== CREANDO BASE DE DATOS SQLite ===")

# Conectar a SQLite (se crea automáticamente)
conexion = sqlite3.connect('data/ventas_asisya.db')
cursor = conexion.cursor()

print(" Base de datos conectada")

# 1. Crear tabla de productos
cursor.execute('''
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_producto INTEGER UNIQUE,
    nombre VARCHAR(200),
    categoria VARCHAR(100),
    precio_base DECIMAL(10,2)
)
''')

# 2. Crear tabla de ventas
cursor.execute('''
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_venta INTEGER,
    fecha DATE,
    id_cliente INTEGER,
    id_producto INTEGER,
    cantidad INTEGER,
    precio_unitario DECIMAL(10,2),
    monto_total DECIMAL(12,2),
    canal VARCHAR(50),
    ciudad VARCHAR(100),
    vendedor VARCHAR(200)
)
''')

# 3. Insertar productos de ejemplo
productos = [
    (501, 'Laptop Gamer', 'Tecnología', 35000),
    (502, 'Smartphone Pro', 'Tecnología', 45000),
    (503, 'Auriculares Inalámbricos', 'Audio', 15000),
    (504, 'Tablet Android', 'Tecnología', 22000),
    (505, 'Smartwatch', 'Tecnología', 25000)
]

cursor.executemany(
    'INSERT OR IGNORE INTO productos (id_producto, nombre, categoria, precio_base) VALUES (?, ?, ?, ?)',
    productos
)

print("Tablas creadas y productos insertados")

# 4. Leer datos limpios y guardar en la base de datos
try:
    datos_limpios = pd.read_csv('data/ventas_procesadas.csv')
    print(f"Leyendo {len(datos_limpios)} registros limpios")
    
    # Insertar ventas en la base de datos
    for index, fila in datos_limpios.iterrows():
        cursor.execute('''
        INSERT INTO ventas 
        (id_venta, fecha, id_cliente, id_producto, cantidad, precio_unitario, monto_total, canal, ciudad, vendedor)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            fila['id_venta'], fila['fecha'], fila['id_cliente'], fila['id_producto'],
            fila['cantidad'], fila['precio_unitario'], fila['monto_total'],
            fila['canal'], fila['ciudad'], fila['vendedor']
        ))
    
    conexion.commit()
    print("Ventas guardadas en la base de datos")
    
except Exception as e:
    print(f"Error: {e}")

# 5. Hacer una consulta para verificar
print("\nCONSULTANDO DATOS GUARDADOS:")
cursor.execute('SELECT COUNT(*) as total_ventas FROM ventas')
total_ventas = cursor.fetchone()[0]
print(f"Total ventas en base de datos: {total_ventas}")

cursor.execute('SELECT SUM(monto_total) as ventas_totales FROM ventas')
ventas_totales = cursor.fetchone()[0]
print(f"Ventas totales: ${ventas_totales:,.2f}")

cursor.execute('SELECT canal, COUNT(*) FROM ventas GROUP BY canal')
canales = cursor.fetchall()
print("Ventas por canal:")
for canal, cantidad in canales:
    print(f"  - {canal}: {cantidad} ventas")

    # Cerrar conexión
conexion.close()
print("\nBASE DE DATOS CREADA EXITOSAMENTE")
print("Archivo: data/ventas_asisya.db")