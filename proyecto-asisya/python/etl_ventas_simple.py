from datetime import datetime, timedelta
import pandas as pd
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extraer_datos():
    """Extrae datos desde los archivos CSV"""
    logger.info("EXTRACCIÓN: Leyendo archivos CSV...")
    
    try:
        df_raw = pd.read_csv('data/ventas_raw.csv')
        df_nuevas = pd.read_csv('data/ventas_nuevas.csv')
        
        datos_combinados = pd.concat([df_raw, df_nuevas], ignore_index=True)
        logger.info(f"EXTRACCIÓN: {len(datos_combinados)} registros leídos")
        return datos_combinados
    
    except Exception as e:
        logger.error(f"ERROR en extracción: {e}")
        return None

def transformar_datos(datos):
    """Limpia y transforma los datos"""
    if datos is None:
        return None
        
    logger.info("TRANSFORMACIÓN: Limpiando datos...")
    
    try:
        # Hacer una copia para no modificar el original
        datos_limpios = datos.copy()
        
        # 1. Arreglar fechas
        datos_limpios['fecha'] = datos_limpios['fecha'].str.replace('/', '-')
        
        # 2. Filtrar cantidades negativas
        datos_limpios = datos_limpios[datos_limpios['cantidad'] > 0]
        
        # 3. Llenar precios vacíos con el promedio
        precio_promedio = datos_limpios['precio_unitario'].mean()
        datos_limpios['precio_unitario'] = datos_limpios['precio_unitario'].fillna(precio_promedio)
        
        # 4. Estandarizar canales
        def estandarizar_canal(canal):
            canal = str(canal).lower().strip()
            if 'online' in canal:
                return 'Online'
            elif 'tienda' in canal:
                return 'Tienda'
            elif 'marketplace' in canal:
                return 'Marketplace'
            else:
                return 'Otro'
        
        datos_limpios['canal'] = datos_limpios['canal'].apply(estandarizar_canal)
        
        # 5. Calcular monto total
        datos_limpios['monto_total'] = datos_limpios['cantidad'] * datos_limpios['precio_unitario']
        
        logger.info(f"TRANSFORMACIÓN: {len(datos_limpios)} registros limpios")
        return datos_limpios
        
    except Exception as e:
        logger.error(f"ERROR en transformación: {e}")
        return None

def cargar_datos(datos_limpios):
    """Guarda los datos limpios"""
    if datos_limpios is None:
        return
        
    logger.info("CARGA: Guardando datos limpios...")
    
    try:
        # Guardar datos limpios
        datos_limpios.to_csv('data/ventas_procesadas.csv', index=False)
        
        # Crear reporte simple
        reporte = {
            'total_registros': len(datos_limpios),
            'ventas_totales': datos_limpios['monto_total'].sum(),
            'fecha_inicio': datos_limpios['fecha'].min(),
            'fecha_fin': datos_limpios['fecha'].max(),
            'canales': datos_limpios['canal'].value_counts().to_dict()
        }
        
        # Guardar reporte
        with open('docs/reporte_etl.txt', 'w') as f:
            f.write("REPORTE ETL - VENTAS ASISYA\n")
            f.write("============================\n")
            f.write(f"Fecha de proceso: {datetime.now()}\n")
            f.write(f"Total registros: {reporte['total_registros']}\n")
            f.write(f"Ventas totales: ${reporte['ventas_totales']:,.2f}\n")
            f.write(f"Período: {reporte['fecha_inicio']} a {reporte['fecha_fin']}\n")
            f.write("Distribución por canal:\n")
            for canal, cantidad in reporte['canales'].items():
                f.write(f"  - {canal}: {cantidad} ventas\n")
        
        logger.info("CARGA: Datos guardados exitosamente")
        logger.info(f"REPORTE: {reporte['total_registros']} registros, ${reporte['ventas_totales']:,.2f} total")
        
    except Exception as e:
        logger.error(f"ERROR en carga: {e}")

def ejecutar_etl_completo():
    """Ejecuta todo el pipeline ETL"""
    logger.info("INICIANDO PIPELINE ETL...")
    
    # Extracción
    datos = extraer_datos()
    
    # Transformación
    datos_limpios = transformar_datos(datos)
    
    # Carga
    cargar_datos(datos_limpios)
    
    logger.info("PIPELINE ETL COMPLETADO")

# Ejecutar si se llama directamente
if __name__ == "__main__":
    ejecutar_etl_completo()