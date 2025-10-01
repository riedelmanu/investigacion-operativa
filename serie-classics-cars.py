import pandas as pd
import matplotlib.pyplot as plt

# Cargar dataset
df = pd.read_csv("sales_data_sample.csv", encoding="latin1")

# Convertir fechas
df["ORDERDATE"] = pd.to_datetime(df["ORDERDATE"])

# Filtrar solo Classic Cars
classic_cars = df[df["PRODUCTLINE"] == "Classic Cars"]

# Agrupar ventas por mes
ventas_mensuales = classic_cars.groupby(pd.Grouper(key="ORDERDATE", freq="M"))["SALES"].sum()

# Graficar la serie
plt.figure(figsize=(12,6))
plt.plot(ventas_mensuales.index, ventas_mensuales.values, marker="o")
plt.title("Serie temporal de ventas - Classic Cars")
plt.xlabel("Fecha")
plt.ylabel("Ventas ($)")
plt.grid(True)
plt.show()
