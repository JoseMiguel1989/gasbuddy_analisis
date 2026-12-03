# =====================================================
# LIMPIEZA DE DATOS — GasBuddy Dataset
# Versión corregida según especificaciones
# =====================================================
import pandas as pd
from pathlib import Path

# =====================================================
# RUTAS RELATIVAS
# =====================================================
CARPETA = Path(__file__).parent
ruta_entrada = CARPETA / "gasbuddy.csv"
ruta_salida = CARPETA / "gasbuddy_limpio.csv"

print("=" * 70)
print("📌 LIMPIEZA DE DATOS — GasBuddy")
print("=" * 70)

# Verificar que el archivo exista
if not ruta_entrada.exists():
    print(f"❌ No se encontró: {ruta_entrada.resolve()}")
    print("💡 Asegúrate de que gasbuddy.csv esté en la misma carpeta que este script")
    exit()

# =====================================================
# PASO 1 — CARGAR Y VERIFICAR COLUMNAS ORIGINALES
# =====================================================
print("📌 PASO 1: Cargar datos y verificar columnas")
print("-" * 70)

df = pd.read_csv(ruta_entrada)
print(f"✅ Cargado: {df.shape[0]} filas × {df.shape[1]} columnas")
print(f"\n🔹 Columnas originales:")
print(df.columns.tolist())
print()

# =====================================================
# PASO 2 — ELIMINAR COLUMNAS QUE NO USARÁMOS
# =====================================================
print("📌 PASO 2: Eliminar columnas innecesarias")
print("-" * 70)

columnas_a_eliminar = [
    "source_url",
    "phone",
    "address_2",
    "currency",
    "country",
    "services_included",
    "DATE_SCRAPED",
    "RUN_START_DATE"
]

df = df.drop(columns=columnas_a_eliminar, errors="ignore")
print(f"✅ Columnas eliminadas: {columnas_a_eliminar}")
print(f"🔹 Quedan: {df.shape[1]} columnas")
print()

# =====================================================
# PASO 3 — RENOMBRAR COLUMNAS (con verificación de errores)
# =====================================================
print("📌 PASO 3: Renombrar columnas")
print("-" * 70)

mapeo_nombres = {
    "loc_name": "nombre_estacion",
    "loc_number": "id_estacion",
    "product_name": "combustible",
    "payment_type": "metodo_pago",
    "postal_code": "codigo_postal",
    "address_1": "direccion",
    "city": "ciudad",
    "state": "estado",
    "price_current": "precio_actual",
    "price_time_stamp": "fecha_precio",
    "overall_rating": "calificacion_general",
    "review_count": "cantidad_resenas",
    "latitude": "latitud",
    "longitude": "longitud"
}

df = df.rename(columns=mapeo_nombres, errors="raise")
print("✅ Todas las columnas renombradas correctamente:")
for col in df.columns:
    print(f"   • {col}")
print()

# =====================================================
# PASO 4 — LIMPPIEZA DE CIUDAD Y ESTADO
# =====================================================
print("📌 PASO 4: Eliminar espacios en ciudad y estado")
print("-" * 70)

df["ciudad"] = df["ciudad"].str.strip()
df["estado"] = df["estado"].str.strip()
print("✅ Espacios eliminados")
print()

# =====================================================
# PASO 5 — CONVERTIR PRECIO: 0 → NaN (método seguro)
# =====================================================
print("📌 PASO 5: Convertir precios = 0 a valor nulo")
print("-" * 70)

ceros_originales = (df["precio_actual"] == 0).sum()
print(f"🔹 Precios con valor 0 encontrados: {ceros_originales}")

# Método más seguro: where() mantiene tipo float en cualquier versión
df["precio_actual"] = df["precio_actual"].where(df["precio_actual"] > 0)

nulos_precio = df["precio_actual"].isna().sum()
print(f"✅ Convertidos a NaN. Ahora hay {nulos_precio} valores nulos en precio")
print(f"🔹 Tipo de dato de precio_actual: {df['precio_actual'].dtype}")
print()

# =====================================================
# PASO 6 — CONVERTIR FECHA
# =====================================================
print("📌 PASO 6: Convertir columna de fecha")
print("-" * 70)

df["fecha_precio"] = pd.to_datetime(df["fecha_precio"], errors="coerce")
print(f"✅ 'fecha_precio' convertida: {df['fecha_precio'].dtype}")
print("ℹ️ No se crean columnas de año/mes — todos los datos son de abril 2022")
print()

# =====================================================
# PASO 7 — REVISAR DUPLICADOS
# =====================================================
print("📌 PASO 7: Revisar filas duplicadas")
print("-" * 70)

duplicados = df.duplicated().sum()
print(f"🔹 Filas duplicadas encontradas: {duplicados}")
print("ℹ️ Nota: Las estaciones aparecen dos veces (Efectivo/Tarjeta) — NO son duplicados, son datos necesarios")
print()

# =====================================================
# PASO 8 — RESUMEN FINAL: NULOS Y TIPOS DE DATOS
# =====================================================
print("=" * 70)
print("📊 RESUMEN FINAL DEL DATASET LIMPIO")
print("=" * 70)

print("\n🔹 Tipos de dato por columna:")
print(df.dtypes)

print("\n🔹 Valores nulos por columna:")
print(df.isna().sum())

nulos_calif = df["calificacion_general"].isna().sum()
nulos_reviews = df["cantidad_resenas"].isna().sum()
print(f"\nℹ️ Nulos en calificación: {nulos_calif} — NO se rellenan, se excluirán en la Pregunta 2")
print(f"ℹ️ Nulos en reseñas: {nulos_reviews}")
print()

# =====================================================
# PASO 9 — GUARDAR ARCHIVO LIMPIO
# =====================================================
print("📌 PASO 9: Guardar archivo limpio")
print("-" * 70)

df.to_csv(ruta_salida, index=False)
print(f"✅ Archivo guardado: {ruta_salida.resolve()}")
print(f"   Filas: {df.shape[0]} | Columnas: {df.shape[1]}")
print()

print("=" * 70)
print("✅ LIMPIEZA COMPLETADA")
print("=" * 70)
