import pandas as pd

def guardar_excel(df: pd.DataFrame, ruta_salida: str) -> None:
    """Exporta un DataFrame a un archivo Excel (.xlsx)."""
    if not ruta_salida.endswith(".xlsx"):
        ruta_salida += ".xlsx"

    df.to_excel(ruta_salida, index=False)
    print(f"Archivo guardado exitosamente en: {ruta_salida}")   