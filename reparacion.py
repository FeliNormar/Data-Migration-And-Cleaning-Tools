"""
Script de Sincronización de Inventarios y Normalización de Datos
Autor: Felipe Norberto Marcelino
Descripción: 
    Herramienta ETL (Extract, Transform, Load) para comparar inventarios físicos vs teóricos.
    1. Detecta discrepancias de codificación (UTF-8/Latin1).
    2. Normaliza códigos de barras dañados por formato Excel (elimina decimales flotantes).
    3. Identifica productos faltantes mediante operaciones de conjuntos (Set theory).
    4. Genera archivo de salida compatible con el sistema de Punto de Venta.
"""

import pandas as pd
import numpy as np

# 1. Cargar los archivos (Manejo de errores de codificación)
archivo_inventario = 'inventario_recuperado.csv'
archivo_catalogo = 'productos.csv'

try:
    df_inventario = pd.read_csv(archivo_inventario)
except UnicodeDecodeError:
    df_inventario = pd.read_csv(archivo_inventario, encoding='latin1')

try:
    df_productos = pd.read_csv(archivo_catalogo)
except UnicodeDecodeError:
    df_productos = pd.read_csv(archivo_catalogo, encoding='latin1')

# 2. Normalizar los códigos de barras (Limpieza de datos)
def limpiar_codigo(x):
    """Elimina espacios y formato decimal incorrecto (.0) de los códigos"""
    if pd.isna(x):
        return None
    s = str(x).strip()
    if s.endswith('.0'):
        s = s[:-2]
    return s

# Aplicamos la limpieza para asegurar que las llaves primarias coincidan
df_inventario['Codigo_str'] = df_inventario['Codigo_de_barras'].apply(limpiar_codigo)
df_productos['Codigo_str'] = df_productos['CodigoBarras'].apply(limpiar_codigo)

# 3. Identificar brechas en el inventario (Gap Analysis)
# Usamos conjuntos (sets) para una comparación rápida y eficiente
codigos_inv = set(df_inventario['Codigo_str'].dropna())
codigos_prod = set(df_productos['Codigo_str'].dropna())

codigos_faltantes = codigos_prod - codigos_inv
df_faltantes = df_productos[df_productos['Codigo_str'].isin(codigos_faltantes)].copy()

print(f"Productos procesados: {len(codigos_prod)}")
print(f"Productos faltantes detectados: {len(codigos_faltantes)}")

# 4. Estructurar el reporte final (Mapeo de columnas)
# Creamos el DataFrame destino con la estructura requerida por el sistema
df_resultado = pd.DataFrame()

# Función para generar 'slugs' o handles URL-friendly
def generar_handle(texto):
    if not isinstance(texto, str): return ""
    return texto.lower().replace(" ", "-").replace("/", "-").replace(".", "-")

# Mapeo de campos: Origen -> Destino
df_resultado['Handle'] = df_faltantes['Nombre'].apply(generar_handle)
df_resultado['Nombre'] = df_faltantes['Nombre']
df_resultado['Codigo_de_barras'] = df_faltantes['Codigo_str']
df_resultado['Coste'] = df_faltantes['PrecioCompra']

# Nombres genéricos para el portafolio
df_resultado['Precio_SUCURSAL'] = df_faltantes['Precio']
df_resultado['En_inventario_SUCURSAL'] = df_faltantes['Stock']
df_resultado['Existencias_bajas_SUCURSAL'] = df_faltantes['StockMinimo']

df_resultado['Categoria'] = df_faltantes['Categoria']
df_resultado['REF'] = df_faltantes['ID']

# Reglas de negocio (Valores por defecto)
df_resultado['Disponibles_para_la_venta'] = 'Y'
df_resultado['Seguir_el_Inventario'] = 'Y'
df_resultado['Vendido_por_peso'] = 'N'

# Formateo de moneda (2 decimales)
df_resultado['Precio_SUCURSAL'] = df_resultado['Precio_SUCURSAL'].apply(
    lambda x: "{:.2f}".format(float(x)) if pd.notnull(x) else x
)

# 6. Exportar resultado final
nombre_salida = 'reporte_faltantes_normalizado.csv'
df_resultado.to_csv(nombre_salida, index=False)
print(f"Archivo generado exitosamente: {nombre_salida}")
