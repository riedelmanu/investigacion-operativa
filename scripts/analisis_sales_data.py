import pandas as pd

file_path = "sales_data_sample.csv" 
df = pd.read_csv(file_path, encoding="latin1")

print(" Info del dataset ")
print(df.info())

print("\n Valores faltantes ")
print(df.isnull().sum())

print("\n Duplicados")
print(df.duplicated().sum())

print("\n Resumen numérico")
print(df.describe())

print("\n Ventas totales por año")
print(df.groupby("YEAR_ID")["SALES"].sum())

print("\n Ventas por línea de producto ")
print(df.groupby("PRODUCTLINE")["SALES"].sum())

print("\n Ventas por país ")
print(df.groupby("COUNTRY")["SALES"].sum())
