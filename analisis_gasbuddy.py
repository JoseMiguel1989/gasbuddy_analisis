# =====================================================
# ANÁLISIS DE DATOS — GasBuddy
# =====================================================
import pandas as pd
import sys
from pathlib import Path

# =====================================================
# CARGAR DATOS
# =====================================================
CARPETA = Path(__file__).parent
ruta_datos = CARPETA / "gasbuddy_limpio.csv"

print("=" * 70)
print("📊 ANÁLISIS DE PRECIOS DE COMBUSTIBLE — GasBuddy")
print("=" * 70)

df = pd.read_csv(ruta_datos)

# ✅ Nombres de columnas (coinciden con gasbuddy_limpio.csv)
COL_COMBUSTIBLE = "combustible"
COL_METODO_PAGO = "metodo_pago"
COL_PRECIO = "precio_actual"
COL_ID = "id_estacion"
COL_CALIF = "calificacion_general"
COL_CIUDAD = "ciudad"

# Verificar que existan
columnas_necesarias = [COL_COMBUSTIBLE, COL_METODO_PAGO, COL_PRECIO, COL_ID, COL_CALIF, COL_CIUDAD]
faltantes = [c for c in columnas_necesarias if c not in df.columns]
if faltantes:
    print(f"❌ No se encontraron estas columnas: {faltantes}")
    sys.exit(1)
print("✅ Todas las columnas necesarias están presentes")

# Filtrar solo combustible Regular
df_regular = df[df[COL_COMBUSTIBLE] == "Regular"].copy()
print(f"✅ Datos cargados — Combustible Regular: {len(df_regular)} registros")
print()

# =====================================================
# PREGUNTA 1: ¿Pagar con tarjeta cuesta más que en efectivo?
# =====================================================
print("=" * 70)
print("❓ PREGUNTA 1: ¿Pagar con tarjeta cuesta más que en efectivo?")
print("=" * 70)

precio_pago = df_regular.groupby(COL_METODO_PAGO)[COL_PRECIO].agg([
    "count", "mean", "min", "max"
]).round(3)
print("\n🔹 Precio promedio por método de pago:")
print(precio_pago)

efectivo_prom = precio_pago.loc["Cash", "mean"]
tarjeta_prom = precio_pago.loc["Credit", "mean"]
dif_prom = tarjeta_prom - efectivo_prom
pct_prom = (dif_prom / efectivo_prom) * 100
print(f"💡 En promedio, pagar con tarjeta cuesta ${dif_prom:.3f} más que en efectivo, "
      f"lo que representa un aumento de {pct_prom:.2f}%.")

pivot_estacion = df_regular.pivot_table(
    index=COL_ID,
    columns=COL_METODO_PAGO,
    values=COL_PRECIO,
    aggfunc="mean"
).dropna()

pivot_estacion["diferencia"] = pivot_estacion["Credit"] - pivot_estacion["Cash"]

mas_caro = (pivot_estacion["diferencia"] > 0).mean() * 100
igual = (pivot_estacion["diferencia"] == 0).mean() * 100
mas_barato = (pivot_estacion["diferencia"] < 0).mean() * 100

print(f"\n🔹 Estaciones con ambos precios disponibles: {len(pivot_estacion)}")
print(f"🔹 Diferencia por estación: mín ${pivot_estacion['diferencia'].min():.3f}, "
      f"prom ${pivot_estacion['diferencia'].mean():.3f}, "
      f"máx ${pivot_estacion['diferencia'].max():.3f}")
print(f"💡 Con tarjeta cuesta más en el {mas_caro:.0f}% de las estaciones, "
      f"cuesta lo mismo en el {igual:.0f}% y cuesta menos en el {mas_barato:.0f}%.")
print()

# =====================================================
# PREGUNTA 2: ¿Relación entre precio y calificación?
# =====================================================
print("=" * 70)
print("❓ PREGUNTA 2: ¿Existe relación entre el precio y la calificación?")
print("=" * 70)

# Promedio por estación (una fila por estación)
df_por_estacion = df_regular.groupby(COL_ID)[COL_PRECIO].mean().reset_index()

# Calificación única por estación
df_calif_unico = df_regular.drop_duplicates(subset=[COL_ID])[[COL_ID, COL_CALIF]].copy()

df_analisis = pd.merge(df_por_estacion, df_calif_unico, on=COL_ID)
df_analisis = df_analisis.dropna(subset=[COL_CALIF]).copy()

print(f"\n🔹 Estaciones únicas con calificación disponible: {len(df_analisis)}")

correlacion = df_analisis[COL_CALIF].corr(df_analisis[COL_PRECIO])
print(f"🔹 Coeficiente de correlación: {correlacion:.4f}")

abs_corr = abs(correlacion)
if abs_corr < 0.1:
    interpretacion = "no existe una relación apreciable entre el precio del combustible y la calificación de la estación."
elif abs_corr < 0.3:
    direccion = "ligeramente más altos" if correlacion > 0 else "ligeramente más bajos"
    interpretacion = f"las estaciones con precios {direccion} tienden a calificaciones ligeramente mejores, pero la relación es muy débil."
else:
    direccion = "positiva" if correlacion > 0 else "negativa"
    interpretacion = f"existe una relación {direccion} entre precio y calificación."

print(f"💡 Esto significa que {interpretacion}")

df_analisis["tramo_calif"] = pd.cut(
    df_analisis[COL_CALIF],
    bins=[0, 3.0, 3.5, 4.0, 4.5, 5.1],
    labels=["≤ 3.0", "3.0 – 3.5", "3.5 – 4.0", "4.0 – 4.5", "4.5 – 5.0"]
)

precio_por_calif = df_analisis.groupby("tramo_calif", observed=False)[COL_PRECIO].agg([
    "count", "mean"
]).round(3)
print("\n🔹 Precio promedio por tramo de calificación:")
print(precio_por_calif)
print(f"💡 El precio promedio varía muy poco entre los distintos rangos de calificación, "
      f"confirmando que la relación entre ambas variables es prácticamente nula.")
print()

# =====================================================
# PREGUNTA 3: Ciudades con al menos 30 estaciones (solo tarjeta)
# =====================================================
print("=" * 70)
print("❓ PREGUNTA 3: ¿Qué ciudades tienen los combustibles más caros y más baratos?")
print("=" * 70)

df_tarjeta = df_regular[df_regular[COL_METODO_PAGO] == "Credit"].copy()

conteo_ciudades = df_tarjeta[df_tarjeta[COL_PRECIO].notna()].groupby(COL_CIUDAD)[COL_ID].nunique()
ciudades_validas = conteo_ciudades[conteo_ciudades >= 30].index

df_ciudades = df_tarjeta[df_tarjeta[COL_CIUDAD].isin(ciudades_validas)]

resumen_ciudad = df_ciudades.groupby(COL_CIUDAD).agg(
    estaciones_con_precio=(COL_ID, "nunique"),
    precio_promedio=(COL_PRECIO, "mean")
).round(3).sort_values("precio_promedio", ascending=True)

print(f"\n🔹 Ciudades con al menos 30 estaciones con precio disponible: {len(resumen_ciudad)}")
print("\n🔹 5 Ciudades más económicas (solo tarjeta):")
print(resumen_ciudad.head(5))
print("\n🔹 5 Ciudades más caras (solo tarjeta):")
print(resumen_ciudad.tail(5))

mas_barata = resumen_ciudad.index[0]
mas_cara = resumen_ciudad.index[-1]
dif_ciudad = resumen_ciudad["precio_promedio"].iloc[-1] - resumen_ciudad["precio_promedio"].iloc[0]
pct_dif_ciudad = (dif_ciudad / resumen_ciudad["precio_promedio"].iloc[0]) * 100

print(f"💡 En precios de tarjeta, {mas_barata} es la ciudad con combustible más económico, "
      f"mientras que {mas_cara} registra los precios más altos. "
      f"La diferencia entre ambas ciudades alcanza los ${dif_ciudad:.3f} por galón, "
      f"un {pct_dif_ciudad:.2f}% más en la ciudad más cara.")
print()

print("=" * 70)
print("✅ ANÁLISIS COMPLETADO")
print("=" * 70)
