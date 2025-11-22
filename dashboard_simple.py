import os
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime

CSV_PATH = "sales_data_2024.csv"
OUTPUT_IMG = "mi_dashboard_ventas.png"

def generar_dataset_ejemplo(n=30, seed=42):
    np.random.seed(seed)
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    products = ["Laptop Pro X1", "Mouse", "Teclado", "Monitor", "Webcam"]
    regions = ["Norte", "Sur", "Este", "Oeste", "Centro"]
    rows = []
    for i in range(n):
        rows.append({
            "Date": dates[i],
            "Product": products[i % len(products)],
            "Region": regions[i % len(regions)],
            "Sales": np.random.randint(100000, 1000000),
            "Quantity": np.random.randint(1, 10)
        })
    df = pd.DataFrame(rows)
    df.to_csv(CSV_PATH, index=False, encoding="utf-8")
    return df

print("=" * 60)
print("PASO 1: CARGANDO DATOS")
print("=" * 60)

df = None
if os.path.exists(CSV_PATH):
    try:
        df = pd.read_csv(CSV_PATH, encoding="utf-8", low_memory=False)
        
        cols = [c.strip() for c in df.columns]
        df.columns = cols
        
        date_col = next((c for c in df.columns if c.lower() == "date"), None)
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
            df = df.dropna(subset=[date_col])
            df = df.rename(columns={date_col: "Date"})
    except Exception as e:
        print(f"[WARN] Error leyendo '{CSV_PATH}': {e}")
        df = None

if df is None:
    df = generar_dataset_ejemplo(n=30)
    created_notice = True
else:
    created_notice = False

required = ["Date", "Product", "Region", "Sales", "Quantity"]
missing = [c for c in required if c not in df.columns]
if missing:
    
    if "Quantity" not in df.columns:
        df["Quantity"] = np.random.randint(1, 10, size=len(df))
    
    if "Date" in df.columns:
        try:
            df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
            df = df.dropna(subset=["Date"])
        except Exception:
            pass

print("✅ Datos cargados")
print(f"   Total de registros: {len(df)}")
print(f"   Columnas: {df.columns.tolist()}")

print("\n" + "=" * 60)
print("PASO 2: CREANDO DASHBOARD")
print("=" * 60)

fig = plt.figure(figsize=(14, 8))
fig.suptitle('DASHBOARD DE VENTAS - DISEÑO FUNCIONAL', fontsize=16,
             fontweight='bold', color='#6A4C93') 

color_bar = "#1ABC9C"                 
color_pie = ["#6A4C93", "#F39C12", "#FF6F61", "#34495E", "#9B59B6"]  
color_line = "#2C3E50"                
color_top = "#08004D"                 

ax1 = plt.subplot(2, 2, 1)

ventas_por_producto = df.groupby("Product", as_index=True)["Sales"].sum().sort_values(ascending=False)

top10 = ventas_por_producto.head(10)
x_pos = range(len(top10))
bars = ax1.bar(x_pos, top10.values, color=color_bar)
ax1.set_xticks(x_pos)
ax1.set_xticklabels(top10.index, rotation=45, ha="right")
ax1.set_title('Ventas por Producto')
ax1.set_ylabel('Ventas ($)')
# Anotar valores
for b in bars:
    h = b.get_height()
    ax1.annotate(f"{h:,.0f}", xy=(b.get_x() + b.get_width() / 2, h),
                 xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=8)

print("✅ Gráfica 1: Ventas por Producto creada")

ax2 = plt.subplot(2, 2, 2)

ventas_por_region = df.groupby("Region", as_index=True)["Sales"].sum().sort_values(ascending=False)
labels_region = ventas_por_region.index.tolist()
sizes = ventas_por_region.values
colores = color_pie[:len(labels_region)]
explode = [0.08 if i == 0 else 0.02 for i in range(len(labels_region))]
ax2.pie(sizes, labels=labels_region, colors=colores, autopct='%1.1f%%', startangle=140, explode=explode, textprops={"fontsize":9})
ax2.set_title('Distribución por Región')
ax2.axis('equal')

print("✅ Gráfica 2: Distribución por Región creada")

ax3 = plt.subplot(2, 2, 3)


df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
ventas_diarias = df.groupby("Date", as_index=True)["Sales"].sum().sort_index()

ventas_diarias = ventas_diarias.asfreq('D', fill_value=0.0)

ax3.plot(ventas_diarias.index, ventas_diarias.values, color=color_line, linewidth=2, marker='o', markersize=4)
ax3.set_title('Tendencia de Ventas Diarias')
ax3.set_xlabel('Fecha')
ax3.set_ylabel('Ventas ($)')
ax3.grid(True, alpha=0.3)
ax3.tick_params(axis='x', rotation=45)

print("✅ Gráfica 3: Tendencia de Ventas creada")


ax4 = plt.subplot(2, 2, 4)

top_5_productos = ventas_por_producto.nlargest(5)
y_pos = range(len(top_5_productos))

ax4.barh(y_pos, top_5_productos.values[::-1], color=color_top)
ax4.set_yticks(y_pos)
ax4.set_yticklabels(top_5_productos.index[::-1])
ax4.set_title('Top 5 Productos Más Vendidos')
ax4.set_xlabel('Ventas ($)')


maxv = top_5_productos.max()
for i, v in enumerate(top_5_productos.values[::-1]):
    ax4.text(v + maxv*0.01, i, f"{v:,.0f}", va='center', fontsize=9)

print("✅ Gráfica 4: Top 5 Productos creada")


plt.tight_layout(rect=[0, 0, 1, 0.95])


print("\n" + "=" * 60)
print("PASO 5: GUARDANDO DASHBOARD")
print("=" * 60)

try:
    plt.savefig(OUTPUT_IMG, dpi=150, bbox_inches='tight')
    print(f"✅ Dashboard guardado como '{OUTPUT_IMG}'")
except Exception as e:
    print(f"[ERROR] Al guardar el dashboard: {e}")

try:
    plt.show()
except Exception:
    
    pass

print("\n" + "=" * 60)
print("¡FELICITACIONES! HAS COMPLETADO TU PRIMER DASHBOARD")
print("=" * 60)
