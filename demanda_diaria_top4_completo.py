#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demanda diaria - Top N productos (por cantidad)
===============================================
Lee un archivo de ventas (Excel o CSV), infiere columnas de fecha/producto/cantidad,
calcula la demanda diaria por producto, selecciona el Top-N productos más vendidos (por unidades),
y guarda:
  - CSV con la serie temporal diaria (índice de fechas, columnas = productos Top-N)
  - PNG con la gráfica de líneas combinada
  - (Opcional) PNGs separados por producto

Uso básico:
    python demanda_diaria_top4_completo.py --input ventas.xlsx --dayfirst

Argumentos principales:
    --input           Ruta al archivo (Excel o CSV).
    --top-n           Cantidad de productos top a considerar (default: 4).
    --date-col        Nombre de la columna de fecha (si querés fijarlo manualmente).
    --product-col     Nombre de la columna de producto.
    --qty-col         Nombre de la columna de cantidad (si no existe, cuenta 1 por fila).
    --filetype        Forzar tipo de archivo: excel | csv (normalmente se infiere por la extensión).
    --sheet           Nombre o índice de la hoja (Excel).
    --sep             Separador del CSV (si aplica). Si no se indica, se intenta inferir.
    --encoding        Encoding para CSV (default: utf-8-sig; fallback: latin1 si falla).
    --dayfirst        Interpretar fechas como DD/MM/YYYY (útil en AR/LatAm).
    --output-prefix   Prefijo de salida (default: daily_demand_topN).
    --separate-charts Guardar también una gráfica por producto.
    --no-combined     No generar la gráfica combinada.
"""
import argparse
import os
from typing import Optional, List

import pandas as pd
import matplotlib
matplotlib.use("Agg")  # backend sin display
import matplotlib.pyplot as plt


# ----------------------- Utilidades -----------------------
def infer_column(possible: List[str], cols: List[str]) -> Optional[str]:
    """Intenta inferir una columna dado un set de alias posibles."""
    norm = [str(c).strip().lower() for c in cols]
    # match exacto
    for p in possible:
        if p in norm:
            return cols[norm.index(p)]
    # match por contención
    for i, c in enumerate(norm):
        for p in possible:
            if p in c:
                return cols[i]
    return None


def load_table(path: str, filetype: Optional[str], sheet=None, sep: Optional[str]=None, encoding: str="utf-8-sig") -> pd.DataFrame:
    """Carga Excel/CSV con pequeñas tolerancias e inferencia básica."""
    if filetype is None:
        ext = os.path.splitext(path)[1].lower()
        if ext in [".xlsx", ".xlsm", ".xls", ".xlsb"]:
            filetype = "excel"
        elif ext in [".csv", ".txt"]:
            filetype = "csv"
        else:
            filetype = "excel"  # por defecto probamos excel

    if filetype == "excel":
        return pd.read_excel(path, sheet_name=sheet)
    elif filetype == "csv":
        # Intentar lectura con o sin separador; fallback de encoding
        try:
            if sep is None:
                return pd.read_csv(path, sep=None, engine="python", encoding=encoding)
            else:
                return pd.read_csv(path, sep=sep, encoding=encoding)
        except UnicodeDecodeError:
            if sep is None:
                return pd.read_csv(path, sep=None, engine="python", encoding="latin1")
            else:
                return pd.read_csv(path, sep=sep, encoding="latin1")
    else:
        raise ValueError(f"Tipo de archivo no soportado: {filetype}")


def ensure_datetime(df: pd.DataFrame, col: str, dayfirst: bool) -> pd.DataFrame:
    """Convierte una columna a datetime y dropea nulos."""
    df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=dayfirst)
    before = len(df)
    df = df.dropna(subset=[col])
    after = len(df)
    if after < before:
        print(f"⚠️  Filas descartadas por fecha inválida: {before - after}")
    return df


# ----------------------- Lógica principal -----------------------
def main():
    ap = argparse.ArgumentParser(description="Demanda diaria Top-N productos por cantidad.")
    ap.add_argument("--input", required=True, help="Ruta al archivo de ventas (Excel o CSV).")
    ap.add_argument("--filetype", choices=["excel", "csv"], help="Forzar tipo de archivo.")
    ap.add_argument("--sheet", help="Hoja de Excel (nombre o índice).")
    ap.add_argument("--sep", help="Separador CSV, por ej. ',' ';' '\\t'. Si se omite se intenta inferir.")
    ap.add_argument("--encoding", default="utf-8-sig", help="Encoding CSV (default utf-8-sig).")
    ap.add_argument("--date-col", help="Nombre de la columna de fecha.")
    ap.add_argument("--product-col", help="Nombre de la columna de producto.")
    ap.add_argument("--qty-col", help="Nombre de la columna de cantidad.")
    ap.add_argument("--dayfirst", action="store_true", help="Interpretar fechas como DD/MM/YYYY.")
    ap.add_argument("--top-n", type=int, default=4, help="Cantidad de productos Top a considerar (default 4).")
    ap.add_argument("--output-prefix", default="daily_demand_topN", help="Prefijo de archivos de salida (sin extensión).")
    ap.add_argument("--separate-charts", action="store_true", help="Guardar una gráfica separada por producto.")
    ap.add_argument("--no-combined", action="store_true", help="No generar gráfica combinada.")
    args = ap.parse_args()

    # 1) Cargar datos
    df = load_table(args.input, args.filetype, args.sheet, args.sep, args.encoding)
    cols = df.columns.tolist()

    # 2) Inferir columnas si no fueron provistas
    if not args.date_col:
        date_aliases = ["date", "fecha", "order_date", "order date", "fecha de venta", "sales date", "day"]
        args.date_col = infer_column(date_aliases, cols)
        if not args.date_col:
            # último intento por parseabilidad
            for c in cols:
                try:
                    pd.to_datetime(df[c], errors="raise", dayfirst=args.dayfirst)
                    args.date_col = c
                    break
                except Exception:
                    pass

    if not args.product_col:
        product_aliases = ["product", "producto", "item", "sku", "product name", "nombre producto", "articulo", "artículo"]
        args.product_col = infer_column(product_aliases, cols)

    if not args.qty_col:
        qty_aliases = ["quantity", "qty", "unidades", "units", "cantidad", "order_quantity", "q", "qty sold", "units sold"]
        args.qty_col = infer_column(qty_aliases, cols)

    if not args.date_col:
        raise SystemExit("❌ No pude inferir la columna de fecha. Indicá --date-col.")
    if not args.product_col:
        raise SystemExit("❌ No pude inferir la columna de producto. Indicá --product-col.")

    # 3) Normalizaciones
    df = ensure_datetime(df, args.date_col, args.dayfirst)

    if args.qty_col:
        df[args.qty_col] = pd.to_numeric(df[args.qty_col], errors="coerce").fillna(0)
        qty_col = args.qty_col
    else:
        qty_col = "_demand_qty"
        df[qty_col] = 1  # cada fila contabiliza 1 unidad si no hay columna de cantidad

    # 4) Top-N productos por cantidad total
    totals = (df.groupby(args.product_col, dropna=False)[qty_col]
                .sum()
                .sort_values(ascending=False))
    topn = totals.head(args.top_n).index.tolist()
    if not topn:
        raise SystemExit("❌ No se encontraron productos para calcular Top-N.")

    print(f"✅ Top-{args.top_n} productos por unidades: {topn}")

    # 5) Agregado diario para Top-N
    daily = (df[df[args.product_col].isin(topn)]
                .groupby([pd.Grouper(key=args.date_col, freq="D"), args.product_col])[qty_col]
                .sum()
                .unstack(fill_value=0)
                .sort_index())

    # Rango de fechas continuo
    if not daily.empty:
        full_idx = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
        daily = daily.reindex(full_idx).fillna(0)
        daily.index.name = "date"

    # 6) Guardar CSV
    csv_path = f"{args.output_prefix}.csv"
    daily.to_csv(csv_path, index=True, encoding="utf-8-sig")
    print(f"💾 CSV guardado en: {csv_path} (filas: {len(daily)})")

    # 7) Gráficas
    def save_combined_chart(df_daily: pd.DataFrame, out_png: str):
        plt.figure(figsize=(12, 6))
        for col in df_daily.columns:
            plt.plot(df_daily.index, df_daily[col], label=str(col))
        plt.title(f"Demanda diaria - Top {len(df_daily.columns)} productos")
        plt.xlabel("Fecha")
        plt.ylabel("Unidades")
        plt.legend()
        plt.tight_layout()
        plt.savefig(out_png, dpi=150, bbox_inches="tight")
        plt.close()

    def save_per_product(df_daily: pd.DataFrame, prefix: str):
        for col in df_daily.columns:
            fig, ax = plt.subplots(figsize=(10, 4.5))
            ax.plot(df_daily.index, df_daily[col])
            ax.set_title(f"Demanda diaria - {col}")
            ax.set_xlabel("Fecha")
            ax.set_ylabel("Unidades")
            fig.tight_layout()
            out = f"{prefix}_{str(col).strip().replace(' ', '_')}.png"
            fig.savefig(out, dpi=150, bbox_inches="tight")
            plt.close(fig)

    if not args.no_combined:
        png_path = f"{args.output_prefix}.png"
        save_combined_chart(daily, png_path)
        print(f"🖼️  Gráfico combinado guardado en: {png_path}")

    if args.separate_charts:
        save_per_product(daily, f"{args.output_prefix}_prod")
        print("🖼️  Gráficos por producto generados.")

    print("✔️  Proceso finalizado sin errores.")

if __name__ == "__main__":
    main()
