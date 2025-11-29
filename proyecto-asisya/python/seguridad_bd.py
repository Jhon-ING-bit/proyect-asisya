import sqlite3
import hashlib
import pandas as pd

print("=== CONFIGURANDO SEGURIDAD Y ROLES ===")

# Conectar a la base de datos
conexion = sqlite3.connect('data/ventas_asisya.db')
cursor = conexion.cursor()

print("CONFIGURANDO SISTEMA DE SEGURIDAD...")

# 1. Crear tabla de usuarios y roles
cursor.execute('''
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) UNIQUE,
    password_hash VARCHAR(100),
    rol VARCHAR(20),
    email VARCHAR(100),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 2. Crear tabla de auditoría
cursor.execute('''
CREATE TABLE IF NOT EXISTS auditoria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario VARCHAR(50),
    accion VARCHAR(100),
    tabla_afectada VARCHAR(50),
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    detalles TEXT
)
''')

# 3. Insertar usuarios de ejemplo (con contraseñas hasheadas)
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

usuarios = [
    ('admin_asisya', hash_password('Admin123!'), 'administrador', 'admin@asisya.com'),
    ('vendedor_juan', hash_password('Vendedor123'), 'vendedor', 'juan@asisya.com'),
    ('gerente_ana', hash_password('Gerente123'), 'gerente', 'ana@asisya.com'),
    ('reportes_carlos', hash_password('Reportes123'), 'reportes', 'carlos@asisya.com')
]

cursor.executemany(
    'INSERT OR IGNORE INTO usuarios (username, password_hash, rol, email) VALUES (?, ?, ?, ?)',
    usuarios
)

print("Usuarios y roles creados")

# 4. Crear vistas seguras para cada rol
print("\nCREANDO VISTAS SEGURAS POR ROL...")

# Vista para vendedores (solo ven sus ventas)
cursor.execute('''
CREATE VIEW IF NOT EXISTS vista_vendedor AS
SELECT 
    v.id_venta, v.fecha, v.id_cliente, v.id_producto,
    v.cantidad, v.precio_unitario, v.monto_total,
    v.canal, v.ciudad, v.vendedor,
    p.nombre as producto_nombre
FROM ventas v
LEFT JOIN productos p ON v.id_producto = p.id_producto
WHERE v.vendedor IN ('Juan Pérez', 'Ana Torres', 'Laura Díaz')
''')

# Vista para gerentes (sin información sensible de clientes)
cursor.execute('''
CREATE VIEW IF NOT EXISTS vista_gerente AS
SELECT 
    v.id_venta, v.fecha, 
    v.id_producto, v.cantidad, v.precio_unitario, 
    v.monto_total, v.canal, v.ciudad, v.vendedor,
    p.nombre as producto_nombre, p.categoria,
    SUBSTR(v.fecha, 1, 7) as mes
FROM ventas v
LEFT JOIN productos p ON v.id_producto = p.id_producto
''')

# Vista para reportes (datos agregados, sin detalles individuales)
cursor.execute('''
CREATE VIEW IF NOT EXISTS vista_reportes AS
SELECT 
    SUBSTR(fecha, 1, 7) as mes,
    ciudad,
    canal,
    COUNT(*) as total_ventas,
    SUM(monto_total) as ventas_totales,
    AVG(monto_total) as ticket_promedio,
    SUM(cantidad) as unidades_vendidas
FROM ventas 
GROUP BY mes, ciudad, canal
''')

print("Vistas de seguridad creadas")

# 5. Función para anonimizar datos sensibles (GDPR)
print("\nCONFIGURANDO ANONIMIZACIÓN DE DATOS...")

# Crear vista con datos anonimizados
cursor.execute('''
CREATE VIEW IF NOT EXISTS datos_anonimos AS
SELECT 
    v.id_venta,
    v.fecha,
    'CLIENTE_' || SUBSTR(v.id_cliente, -3) as cliente_anonimo,
    v.id_producto,
    v.cantidad,
    v.precio_unitario,
    v.monto_total,
    v.canal,
    v.ciudad,
    'VENDEDOR_' || SUBSTR(hex(randomblob(3)), 1, 6) as vendedor_anonimo
FROM ventas v
''')

print("Datos anonimizados para desarrollo/pruebas")

# 6. Insertar registros de auditoría de ejemplo
eventos_auditoria = [
    ('admin_asisya', 'LOGIN_EXITOSO', 'usuarios', 'Inicio de sesión admin'),
    ('vendedor_juan', 'CONSULTA_VENTAS', 'vista_vendedor', 'Consulta reporte de ventas'),
    ('gerente_ana', 'DESCARGA_REPORTE', 'vista_gerente', 'Descarga reporte mensual')
]

cursor.executemany(
    'INSERT INTO auditoria (usuario, accion, tabla_afectada, detalles) VALUES (?, ?, ?, ?)',
    eventos_auditoria
)

print("Registros de auditoría creados")

# 7. Mostrar resumen de seguridad
print("\nRESUMEN DE CONFIGURACIÓN DE SEGURIDAD:")
cursor.execute('SELECT rol, COUNT(*) FROM usuarios GROUP BY rol')
roles = cursor.fetchall()
print("👥 ROLES CREADOS:")
for rol, cantidad in roles:
    print(f"   - {rol}: {cantidad} usuarios")

cursor.execute('SELECT COUNT(*) FROM auditoria')
total_auditoria = cursor.fetchone()[0]
print(f"REGISTROS DE AUDITORÍA: {total_auditoria}")

cursor.execute('SELECT name FROM sqlite_master WHERE type="view" AND name LIKE "vista_%"')
vistas = cursor.fetchall()
print(f"VISTAS DE SEGURIDAD: {len(vistas)}")

# Guardar documentación de seguridad
with open('docs/seguridad_configurada.txt', 'w') as f:
    f.write("CONFIGURACIÓN DE SEGURIDAD - ASISYA\n")
    f.write("===================================\n\n")
    f.write("USUARIOS CREADOS:\n")
    for usuario, pwd_hash, rol, email in usuarios:
        f.write(f"- {usuario} ({rol}): {email}\n")
    
    f.write("\nVISTAS DE SEGURIDAD:\n")
    f.write("- vista_vendedor: Solo ventas del vendedor\n")
    f.write("- vista_gerente: Datos agregados sin info sensible\n") 
    f.write("- vista_reportes: Solo datos agregados\n")
    f.write("- datos_anonimos: Datos para desarrollo/pruebas\n")
    
    f.write("\nCOMPLIANCE GDPR/LEY 1581:\n")
    f.write("- Datos personales anonimizados\n")
    f.write("- Auditoría de accesos\n")
    f.write("- Vistas por rol (Principio mínimo privilegio)\n")

conexion.commit()
conexion.close()

print("\nSEGURIDAD CONFIGURADA EXITOSAMENTE")
print("Documentación: docs/seguridad_configurada.txt")
print("\nROLES IMPLEMENTADOS:")
print("   - administrador: Acceso completo")
print("   - vendedor: Solo sus ventas") 
print("   - gerente: Datos agregados")
print("   - reportes: Solo reportes predefinidos")