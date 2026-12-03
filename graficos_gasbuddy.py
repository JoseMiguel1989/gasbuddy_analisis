# =====================================================
# GRÁFICOS DEL ANÁLISIS — GasBuddy
# =====================================================
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
from pathlib import Path

# =====================================================
# CONFIGURACIÓN
# =====================================================
CARPETA = Path(__file__).parent
ruta_datos = CARPETA / "gasbuddy_limpio.csv"
carpeta_graficos = CARPETA / "graficos"
carpeta_graficos.mkdir(exist_ok=True)

df = pd.read_csv(ruta_datos)

# Nombres de columnas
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

sns.set_style("whitegrid")
plt.rcParams["font.size"] = 11

# Filtrar solo combustible Regular
df_regular = df[df[COL_COMBUSTIBLE] == "Regular"].copy()

# =====================================================
# DATOS COMPARTIDOS
# =====================================================
# P1: Diferencia por estación
pivot_estacion = df_regular.pivot_table(
    index=COL_ID,
    columns=COL_METODO_PAGO,
    values=COL_PRECIO,
    aggfunc="mean"
).dropna()
pivot_estacion["diferencia"] = pivot_estacion["Credit"] - pivot_estacion["Cash"]

mas_caro_pct = (pivot_estacion["diferencia"] > 0).mean() * 100
dif_prom = pivot_estacion["diferencia"].mean()
dif_prom_pct = (dif_prom / pivot_estacion["Cash"].mean()) * 100

# P2: Precio por tramo de calificación
df_por_estacion = df_regular.groupby(COL_ID)[COL_PRECIO].mean().reset_index()
df_calif_unico = df_regular.drop_duplicates(subset=[COL_ID])[[COL_ID, COL_CALIF]].copy()
df_analisis = pd.merge(df_por_estacion, df_calif_unico, on=COL_ID).dropna(subset=[COL_CALIF]).copy()

df_analisis["tramo_calif"] = pd.cut(
    df_analisis[COL_CALIF],
    bins=[0, 3.0, 3.5, 4.0, 4.5, 5.1],
    labels=["≤ 3.0", "3.0 – 3.5", "3.5 – 4.0", "4.0 – 4.5", "4.5 – 5.0"]
)
precio_por_calif = df_analisis.groupby("tramo_calif", observed=False)[COL_PRECIO].mean().round(3)
correlacion = df_analisis[COL_CALIF].corr(df_analisis[COL_PRECIO])

# P3: Ciudades más baratas y más caras (solo tarjeta)
df_tarjeta = df_regular[df_regular[COL_METODO_PAGO] == "Credit"].copy()
conteo_ciudades = df_tarjeta[df_tarjeta[COL_PRECIO].notna()].groupby(COL_CIUDAD)[COL_ID].nunique()
ciudades_validas = conteo_ciudades[conteo_ciudades >= 30].index
df_ciudades = df_tarjeta[df_tarjeta[COL_CIUDAD].isin(ciudades_validas)]

resumen_ciudad = df_ciudades.groupby(COL_CIUDAD)[COL_PRECIO].mean().round(3).sort_values()
mas_baratas = resumen_ciudad.head(5)
mas_caras = resumen_ciudad.tail(5)
dif_ciudad = mas_caras.iloc[-1] - mas_baratas.iloc[0]
pct_dif_ciudad = (dif_ciudad / mas_baratas.iloc[0]) * 100

# =====================================================
# GRÁFICO 1 — Histograma de la diferencia Tarjeta - Efectivo
# =====================================================
fig1, ax1 = plt.subplots(figsize=(8, 5))
sns.histplot(pivot_estacion["diferencia"], bins=40, kde=True, color="#3498DB", ax=ax1)

ax1.axvline(x=0, color="#E74C3C", linestyle="--", linewidth=2, label="Sin diferencia")
ax1.axvline(x=dif_prom, color="#27AE60", linestyle="--", linewidth=2, label=f"Promedio: +${dif_prom:.3f}")

ax1.set_title(f"Diferencia de Precio: Tarjeta − Efectivo\n"
              f"En el {mas_caro_pct:.0f}% de las estaciones, tarjeta es más cara", fontsize=13, pad=15)
ax1.set_xlabel("Diferencia de Precio por Galón ($)", fontsize=12)
ax1.set_ylabel("Cantidad de Estaciones", fontsize=12)
ax1.legend(fontsize=10)

plt.tight_layout()
fig1.savefig(carpeta_graficos / "grafico1_diferencia_pago.png", dpi=300)
plt.show()

# =====================================================
# GRÁFICO 2 — Precio por tramo de calificación
# =====================================================
fig2, ax2 = plt.subplots(figsize=(8, 5))
tramos = precio_por_calif.index
valores = precio_por_calif.values

bars2 = ax2.bar(tramos, valores, color="#4A90E2", alpha=0.8)

for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height + 0.005,
             f"${height:.2f}", ha="center", fontsize=10)

ax2.set_title(f"Precio por Nivel de Calificación\n"
              f"Correlación: {correlacion:.4f} → diferencias muy pequeñas", fontsize=13, pad=15)
ax2.set_xlabel("Calificación de la Estación", fontsize=12)
ax2.set_ylabel("Precio Promedio por Galón ($)", fontsize=12)
ax2.tick_params(axis='x', rotation=15)

plt.tight_layout()
fig2.savefig(carpeta_graficos / "grafico2_precio_por_calificacion.png", dpi=300)
plt.show()

# =====================================================
# GRÁFICO 3 — Ciudades más baratas y más caras
# =====================================================
fig3, ax3 = plt.subplots(figsize=(10, 6))

datos_grafico = pd.concat([mas_baratas, mas_caras])
colores_barras = ["#2ECC71"] * 5 + ["#E74C3C"] * 5

bars3 = ax3.barh(datos_grafico.index, datos_grafico.values, color=colores_barras)

for i, bar in enumerate(bars3):
    width = bar.get_width()
    ax3.text(width + 0.01, bar.get_y() + bar.get_height()/2.,
             f"${width:.3f}", va="center", fontsize=10)

ax3.set_title("5 Ciudades Más Económicas vs 5 Más Caras — Precio con Tarjeta", fontsize=14, pad=15)
ax3.set_xlabel("Precio Promedio por Galón ($)", fontsize=12)
ax3.set_xlim(0, 6.3)

plt.tight_layout()
fig3.savefig(carpeta_graficos / "grafico3_ciudades.png", dpi=300)
plt.show()

# =====================================================
# TRES CONCLUSIONES (calculadas dinámicamente)
# =====================================================
print("\n" + "=" * 70)
print("📋 CONCLUSIONES DEL ANÁLISIS")
print("=" * 70)
print(f"1. Pagar con tarjeta cuesta en promedio ${dif_prom:.3f} más que en efectivo ({dif_prom_pct:.2f} %), "
      f"siendo más cara en el {mas_caro_pct:.0f} % de las estaciones.")
print(f"2. No hay relación apreciable entre calificación y precio: correlación de {correlacion:.4f}, "
      f"las estaciones mejor valoradas cuestan solo unos centavos menos.")
print(f"3. {mas_baratas.index[0]} es la ciudad más económica (${mas_baratas.iloc[0]:.3f}/galón), "
      f"mientras que {mas_caras.index[-1]} es la más cara (${mas_caras.iloc[-1]:.3f}/galón), "
      f"con una diferencia de ${dif_ciudad:.3f} ({pct_dif_ciudad:.2f} %).")
print("=" * 70)
print(f"\n✅ Los 3 gráficos se guardaron en: {carpeta_graficos.resolve()}")
