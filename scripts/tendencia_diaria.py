import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Cargar dataset
df = pd.read_csv("sales_data_sample.csv", encoding="latin1")
df["ORDERDATE"] = pd.to_datetime(df["ORDERDATE"])

# Lista de productos a analizar
productos = ["Motorcycles", "Classic Cars", "Vintage Cars", "Trucks and Buses"]

for producto in productos:
    # Filtrar dataset por producto
    subset = df[df["PRODUCTLINE"] == producto]

    # Agrupar ventas diarias
    ventas_diarias = subset.groupby(pd.Grouper(key="ORDERDATE", freq="D"))["SALES"].sum().reset_index()

    # Calcular promedio móvil (30 días)
    ventas_diarias["PromedioMovil30"] = ventas_diarias["SALES"].rolling(window=30).mean()

    # Calcular tendencia con NumPy (sin sklearn)
    X = np.arange(len(ventas_diarias))
    y = ventas_diarias["SALES"].fillna(0).values
    coef = np.polyfit(X, y, 1)  # coef[0] = pendiente, coef[1] = intercepto
    tendencia = np.polyval(coef, X)

    # Graficar
    plt.figure(figsize=(14,6))
    plt.plot(ventas_diarias["ORDERDATE"], ventas_diarias["SALES"], label="Ventas diarias", alpha=0.4)
    plt.plot(ventas_diarias["ORDERDATE"], ventas_diarias["PromedioMovil30"], label="Promedio móvil (30 días)", color="red", linewidth=2)
    plt.plot(ventas_diarias["ORDERDATE"], tendencia, label="Tendencia (regresión lineal)", color="green", linewidth=2)
    plt.title(f"Demanda diaria - {producto}")
    plt.xlabel("Fecha")
    plt.ylabel("Ventas diarias ($)")
    plt.legend()
    plt.grid(True)
    plt.show()
