# 🛢️ Análisis de Precios de Combustible — GasBuddy

Este proyecto analiza precios de gasolina en estaciones de servicio de California, explorando cómo varían según el método de pago, la calificación de la estación y la ubicación.

---

## 📊 Sobre el Dataset

- **Archivo original:** `gas_buddy_2022-04-18.csv`
- **Fuente:** Origen no especificado; los datos corresponden a precios reportados en GasBuddy entre el 13 y el 17 de abril de 2022.
- **Datos totales:** 53,737 registros con 6 tipos de combustible y aproximadamente 9,471 estaciones
- **Datos utilizados en este análisis:** 14,690 registros correspondientes a combustible Regular
- **Fecha de captura:** 13 al 17 de abril de 2022

---

## ❓ Preguntas del Análisis

1. ¿Pagar con tarjeta cuesta más que en efectivo? ¿Cuánto y en cuántas estaciones?
2. ¿Existe relación entre el precio del combustible y la calificación de la estación?
3. ¿Qué ciudades tienen el combustible más económico y cuáles el más caro?

---

## 📋 Conclusiones Principales

### 1. 💳 Método de Pago vs Precio

> En las estaciones que aceptan ambos métodos de pago, pagar con tarjeta cuesta en promedio **$0.101 más por galón** que en efectivo — un aumento del **1.81 %**. Es más caro con tarjeta en el **89 %** de las estaciones, cuesta lo mismo en el 9 % y es más barato solo en el 2 %.

![Diferencia tarjeta − efectivo](graficos/grafico1_diferencia_pago.png)

---

### 2. ⭐ Calificación vs Precio

> Casi no hay relación entre precio y calificación (correlación **−0.065**). Las estaciones mejor calificadas son apenas unos centavos más baratas que las peor calificadas: promedio de **$5.64** frente a **$5.72**, una diferencia de solo 8 centavos por galón.

![Precio por nivel de calificación](graficos/grafico2_precio_por_calificacion.png)

---

### 3. 🏙️ Ciudades Más Baratas y Más Caras (solo precios con tarjeta)

> **Modesto** es la ciudad con combustible más económico ($5.345/galón), mientras que **Van Nuys** registra los precios más altos ($5.878/galón). La diferencia entre ambas ciudades alcanza los **$0.533 por galón**, casi un **10 % más caro**.

![5 ciudades más económicas vs 5 más caras](graficos/grafico3_ciudades.png)

---

## 🚀 Cómo Ejecutar el Proyecto

### Paso 1 — Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 2 — Preparar los datos
Renombra el archivo original a `gasbuddy.csv` y colócalo junto a los scripts.

### Paso 3 — Ejecutar en orden
```bash
python limpieza_datos.py      # genera gasbuddy_limpio.csv
python analisis_gasbuddy.py   # imprime los resultados
python graficos_gasbuddy.py   # guarda las imágenes en graficos/
```

## ⚠️ Limitaciones
- Una sola captura (abril de 2022, entre el 13 y el 17): no se puede analizar la evolución en el tiempo.
- Solo California: no hay comparación entre estados.
- Solo combustible Regular; los otros combustibles no se analizaron.
- En las ciudades, solo las que tienen 30 o más estaciones con precio, y con tarjeta; hay ciudades con apenas 30 o 31 estaciones (Burbank, Van Nuys).
- En todo el dataset, cerca del **29 %** de los valores originales de precio venían en cero (15,813 de 53,737 registros). Estos fueron tratados como valores faltantes y excluidos de los promedios.
