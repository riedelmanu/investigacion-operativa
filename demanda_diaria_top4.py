import pandas as pd
import matplotlib.pyplot as plt

# Cargar dataset
df = pd.read_csv("sales_data_sample.csv", encoding="latin1")

# Convertir fecha
df["ORDERDATE"] = pd.to_datetime(df["ORDERDATE"])

# Agrupar ventas totales por producto
ventas_por_producto = df.groupby("PRODUCTLINE")["SALES"].sum().sort_values(ascending=False)

# Seleccionar los 4 productos más vendidos
top4 = ventas_por_producto.head(4).index.tolist()
print("Top 4 productos más vendidos:", top4)

# Filtrar dataset solo con esos productos
df_top4 = df[df["PRODUCTLINE"].isin(top4)]

# Agrupar ventas diarias por producto
ventas_diarias = df_top4.groupby([pd.Grouper(key="ORDERDATE", freq="D"), "PRODUCTLINE"])["SALES"].sum().reset_index()

# Graficar demanda diaria de los top 4 productos
plt.figure(figsize=(14,7))
for producto in top4:
    subset = ventas_diarias[ventas_diarias["PRODUCTLINE"] == producto]
    plt.plot(subset["ORDERDATE"], subset["SALES"], label=producto)

plt.title("Demanda diaria de los 4 productos más vendidos")
plt.xlabel("Fecha")
plt.ylabel("Ventas diarias ($)")
plt.legend()
plt.grid(True)
plt.show()
