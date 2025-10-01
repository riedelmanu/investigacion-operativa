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

# Graficar demanda diaria de cada producto por separado
for producto in top4:
    subset = ventas_diarias[ventas_diarias["PRODUCTLINE"] == producto]
    plt.figure(figsize=(12,5))
    plt.plot(subset["ORDERDATE"], subset["SALES"], marker="o")
    plt.title(f"Demanda diaria - {producto}")
    plt.xlabel("Fecha")
    plt.ylabel("Ventas diarias ($)")
    plt.grid(True)
    plt.show()
