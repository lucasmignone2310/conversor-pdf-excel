import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox

import docx
import pandas as pd
import pdfplumber
import pymupdf as fitz
import pytesseract
from pdf2docx import Converter

from extractores.ia import extraer_con_ia
from extractores.offline import extraer_offline
from exportadores.excel import guardar_excel

if getattr(sys, "frozen", False):
    ruta_base = sys._MEIPASS
    pytesseract.pytesseract.tesseract_cmd = os.path.join(ruta_base, "Tesseract-OCR", "tesseract.exe")
else:
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def convertir_documento_digital(ruta_pdf, ruta_excel):
    """Extrae tabla o texto de la primera página de un PDF digital con pdfplumber."""
    with pdfplumber.open(ruta_pdf) as pdf:
        primera_pagina = pdf.pages[0]
        tabla = primera_pagina.extract_table()

        if tabla:
            df = pd.DataFrame(tabla)
            mensaje_texto = "El PDF digital ha sido convertido exitosamente a Excel."
        else:
            texto_crudo = primera_pagina.extract_text() or ""
            datos_crudos = [[r.strip()] for r in texto_crudo.split("\n") if r.strip()]
            df = pd.DataFrame(datos_crudos)
            mensaje_texto = "No se detectaron tablas. Se exportó el texto en la Columna A."

        df.to_excel(ruta_excel, index=False, header=False)
        messagebox.showinfo("Conversión Exitosa", mensaje_texto)


def convertir_a_word(ruta_pdf, ruta_word):
    cv = Converter(ruta_pdf)
    cv.convert(ruta_word)
    cv.close()


def convertir_a_word_con_ocr(ruta_pdf, ruta_word):
    pdf_escaneado = fitz.open(ruta_pdf)
    primera_pagina = pdf_escaneado[0]
    imagen = primera_pagina.get_pixmap(matrix=fitz.Matrix(3, 3))
    imagen.save("pagina1.png")

    pdf_transcrito = pytesseract.image_to_string("pagina1.png", lang="spa")
    doc_word = docx.Document()
    doc_word.add_paragraph(pdf_transcrito)
    doc_word.save(ruta_word)

    pdf_escaneado.close()
    os.remove("pagina1.png")


def ejecutar_offline_a_excel(ruta_pdf, ruta_excel):
    """Ejecuta el extractor offline y guarda el Excel si encontró tablas."""
    df = extraer_offline(ruta_pdf)
    if df.empty:
        messagebox.showwarning("Sin datos", "El modo Offline no detectó tablas en este PDF.")
    else:
        guardar_excel(df, ruta_excel)
        messagebox.showinfo("Conversión Exitosa", "Se procesó con Modo Offline (OCR) y se guardó en Excel.")


def seleccionar_archivo_excel():
    ruta_pdf = filedialog.askopenfilename(filetypes=[("Archivos PDF", "*.pdf")])
    if not ruta_pdf:
        return

    ruta_excel = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Archivos Excel", "*.xlsx")])
    if not ruta_excel:
        return

    modo = modo_extraccion.get()

    if modo == "ia":
        try:
            df = extraer_con_ia(ruta_pdf)
            guardar_excel(df, ruta_excel)
            messagebox.showinfo("Conversión Exitosa", "El PDF se procesó con Gemini IA y se guardó en Excel.")
        except Exception as e:
            usar_plan_b = messagebox.askyesno(
                "Error en Modo IA",
                f"No se pudo procesar con Gemini:\n{e}\n\n¿Querés intentar automáticamente con el Modo Offline (OCR)?"
            )
            if usar_plan_b:
                ejecutar_offline_a_excel(ruta_pdf, ruta_excel)

    elif modo == "offline":
        ejecutar_offline_a_excel(ruta_pdf, ruta_excel)

    else:
        convertir_documento_digital(ruta_pdf, ruta_excel)


def seleccionar_archivo_word():
    ruta_pdf = filedialog.askopenfilename(filetypes=[("Archivos PDF", "*.pdf")])
    if not ruta_pdf:
        return

    ruta_word = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Archivos Word", "*.docx")])
    if not ruta_word:
        return

    if modo_extraccion.get() == "offline":
        convertir_a_word_con_ocr(ruta_pdf, ruta_word)
    else:
        convertir_a_word(ruta_pdf, ruta_word)

    messagebox.showinfo("Éxito", "El archivo se convirtió a Word correctamente.")


# --- INTERFAZ GRÁFICA (TKINTER) ---
ventana = tk.Tk()
ventana.title("Conversor de PDF a Excel y Word")
ventana.geometry("420x360")
ventana.config(bg="#f0f0f0")

tk.Label(
    ventana,
    text="Transformá tus PDF a Excel y Word",
    bg="#f0f0f0",
    font=("Segoe UI", 12, "bold")
).pack(pady=15)

modo_extraccion = tk.StringVar(value="ia")

frame_modos = tk.Frame(ventana, bg="#f0f0f0")
frame_modos.pack(pady=5)

tk.Radiobutton(
    frame_modos, text="Modo IA (Gemini - Recomendado)",
    variable=modo_extraccion, value="ia", bg="#f0f0f0", font=("Segoe UI", 9), cursor="hand2"
).pack(anchor="w")

tk.Radiobutton(
    frame_modos, text="Modo Offline (OCR - Sin internet)",
    variable=modo_extraccion, value="offline", bg="#f0f0f0", font=("Segoe UI", 9), cursor="hand2"
).pack(anchor="w")

tk.Radiobutton(
    frame_modos, text="Modo Digital Rápido (PDF con texto)",
    variable=modo_extraccion, value="digital", bg="#f0f0f0", font=("Segoe UI", 9), cursor="hand2"
).pack(anchor="w")

tk.Button(
    ventana, text="Convertir a Excel", command=seleccionar_archivo_excel,
    bg="#28a745", fg="white", font=("Segoe UI", 10, "bold"), width=22, cursor="hand2"
).pack(pady=(20, 10))

tk.Button(
    ventana, text="Convertir a Word", command=seleccionar_archivo_word,
    bg="#007bff", fg="white", font=("Segoe UI", 10, "bold"), width=22, cursor="hand2"
).pack(pady=5)

ventana.mainloop()