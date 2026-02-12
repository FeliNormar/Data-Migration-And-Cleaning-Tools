import pandas as pd

# 1. Cargar los archivos
df_inventario = pd.read_csv('inventario_recuperado.csv')

# Intentar leer con codificación estándar, si falla usar latin1
try:
    df_productos = pd.read_csv('productos.csv')
except:
    df_productos = pd.read_csv('productos.csv', encoding='latin1')

# 2. Normalizar los códigos de barras (eliminar espacios y decimales extra como .0)
def limpiar_codigo(x):
    if pd.isna(x):
        return None
    s = str(x).strip()
    if s.endswith('.0'):
        s = s[:-2]
    return s

df_inventario['Codigo_str'] = df_inventario['Codigo_de_barras'].apply(limpiar_codigo)
df_productos['Codigo_str'] = df_productos['CodigoBarras'].apply(limpiar_codigo)

# 3. Identificar productos faltantes
# (Están en productos.csv pero NO en inventario_recuperado.csv)
codigos_inv = set(df_inventario['Codigo_str'].dropna())
codigos_prod = set(df_productos['Codigo_str'].dropna())

codigos_faltantes = codigos_prod - codigos_inv
df_faltantes = df_productos[df_productos['Codigo_str'].isin(codigos_faltantes)].copy()

# 4. Crear el DataFrame con el formato exacto del primer archivo
df_resultado = pd.DataFrame(columns=df_inventario.columns.drop('Codigo_str'))

# 5. Mapear las columnas correspondientes de un archivo al otro
def generar_handle(texto):
    if not isinstance(texto, str): return ""
    return texto.lower().replace(" ", "-").replace("/", "-").replace(".", "-")

df_resultado['Handle'] = df_faltantes['Nombre'].apply(generar_handle)
df_resultado['Nombre'] = df_faltantes['Nombre']
df_resultado['Codigo_de_barras'] = df_faltantes['Codigo_str']
df_resultado['Coste'] = df_faltantes['PrecioCompra']
df_resultado['Precio_FARMACIA_EXPRSS'] = df_faltantes['Precio']
df_resultado['En_inventario_FARMACIA_EXPRSS'] = df_faltantes['Stock']
df_resultado['Existencias_bajas_FARMACIA_EXPRSS'] = df_faltantes['StockMinimo']
df_resultado['Categoria'] = df_faltantes['Categoria']
df_resultado['REF'] = df_faltantes['ID']

# Rellenar valores por defecto para mantener consistencia con tu formato
df_resultado['Disponibles_para_la_venta_FARMACIA_EXPRSS'] = 'Y'
df_resultado['Seguir_el_Inventario'] = 'Y'
df_resultado['Vendido_por_peso'] = 'N'

# Formatear precio a 2 decimales
df_resultado['Precio_FARMACIA_EXPRSS'] = df_resultado['Precio_FARMACIA_EXPRSS'].apply(
    lambda x: "{:.2f}".format(float(x)) if pd.notnull(x) else x
)

# 6. Guardar el resultado
df_resultado.to_csv('productos_faltantes_formato_correcto.csv', index=False)