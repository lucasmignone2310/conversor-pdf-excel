import os
import sys
import pandas as pd
from img2table.document import PDF
from img2table.ocr import TesseractOCR

if getattr(sys, "frozen", False):
    TESSERACT_PATH = os.path.join(sys._MEIPASS, "Tesseract-OCR")
else:
    TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR"

if TESSERACT_PATH not in os.environ["PATH"]:
    os.environ["PATH"] += f";{TESSERACT_PATH}"

def extraer_offline(ruta_pdf: str, paginas: list[int] | None = None) -> pd.DataFrame:
    """Extrae tablas de un PDF escaneado usando Tesseract + img2table (sin internet)."""
    print(f"Procesando '{ruta_pdf}' en modo Offline (OCR)...")
    ocr = TesseractOCR(lang="spa")

    pdf = PDF(src=ruta_pdf, pages=paginas)
    tablas = pdf.extract_tables(ocr=ocr, min_confidence=30)

    lista_dtf = []
    for tablas_pagina in tablas.values():
        for tabla in tablas_pagina:
            lista_dtf.append(tabla.df)

    if not lista_dtf:
        return pd.DataFrame()

    df_final = pd.concat(lista_dtf, ignore_index=True)

    # Limpieza genérica de saltos de línea y caracteres residuales del OCR
    for col in df_final.columns:
        if df_final[col].dtype == object:
            df_final[col] = (
                df_final[col]
                .astype(str)
                .str.replace("\n", " ", regex=False)
                .str.replace("|", "", regex=False)
                .str.strip()
            )

    return df_final