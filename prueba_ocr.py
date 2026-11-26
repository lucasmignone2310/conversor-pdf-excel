from img2table.document import PDF
from img2table.ocr import TesseractOCR
import pandas as pd
import os

os.environ["PATH"] += r";C:\Program Files\Tesseract-OCR"

ocr = TesseractOCR(lang="spa")

lista_dtf = []

ruta_pdf = "20261124 MEDICAMENTOS LIC 9-2026.pdf"

pdf = PDF(src = ruta_pdf, pages=[3, 4, 5, 6])

tablas = pdf.extract_tables(ocr=ocr,  min_confidence=30)

for tablas_pagina in tablas.values():
    for tabla in tablas_pagina:
        lista_dtf.append(tabla.df)

df_final = pd.concat(lista_dtf, ignore_index=True)
df_final = df_final[[0,1,2,4]].copy()
df_final.columns = ["Item","Cantidad","Unidad","Descripcion"]

no_es_membrete = df_final["Item"] != df_final["Descripcion"]

tiene_numero = df_final["Item"].astype(str).str.contains(r"\d", na=False) | df_final["Cantidad"].astype(str).str.contains(r"\d", na=False)

df_final = df_final[no_es_membrete & tiene_numero].copy()

df_final["Descripcion"] = df_final["Descripcion"].str.replace("\n", " ", regex=False)
df_final["Cantidad"] = (df_final["Cantidad"].str.replace("|", "", regex=False).str.replace("/", "", regex=False))

df_final.to_excel("licitacion_prueba.xlsx", index=False, header=True)