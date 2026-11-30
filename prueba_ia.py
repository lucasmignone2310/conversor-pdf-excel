from google import genai 
from dotenv import load_dotenv
import json
import pandas as pd

load_dotenv()  # Carga las variables de entorno desde el archivo .env

client = genai.Client()

print("Subiendo PDF...")

archivo_pdf = client.files.upload(file="20261124 MEDICAMENTOS LIC 9-2026.pdf")

prompt = """
Sos un asistente experto en procesamiento de documentos administrativos, licitaciones y pedidos de cotización.
Analizá el documento adjunto y extraé TODOS los productos o insumos solicitados en las tablas.

Reglas de extracción:
1. Ignorá membretes, datos del organismo, encabezados repetidos entre páginas, pies de página, textos legales, firmas y subtotales.
2. Si la descripción de un producto ocupa varios renglones, unila en un solo texto limpio sin saltos de línea.
3. Los nombres de las columnas pueden variar según el documento. Mapealos siempre a estas 3 claves exactas:
   - "Item": número de renglón, ítem u orden (si no tiene, usá null).
   - "Descripcion": nombre completo y detalle del producto, medicamento o insumo (incluí unidad/presentación si forma parte del detalle).
   - "Cantidad": cantidad solicitada (solo el número o valor correspondiente).

Formato de salida obligatorio:
Devolvé ÚNICAMENTE un JSON válido que sea una lista de objetos, sin texto introductorio, sin explicaciones y sin bloques de código markdown (no uses ```json).

Ejemplo del formato esperado:
[
  {"Item": "1", "Descripcion": "GUANTES DE LATEX DESCARTABLES TALLE M", "Cantidad": "500"},
  {"Item": "2", "Descripcion": "GASAS ESTERILES 10X10 CM", "Cantidad": "200"}
]
"""

print("Enviando solicitud al modelo Gemini...")
respuesta = client.models.generate_content(model="gemini-3.5-flash-lite", contents= [ archivo_pdf, prompt])

texto_limpio = respuesta.text.replace("```json", "").replace("```", "").strip()

datos = json.loads(texto_limpio)

df = pd.DataFrame(datos)
df.to_excel("prueba.xlsx", index = False)

client.files.delete(name = archivo_pdf.name)
print("Listo archivo Excel generado con exito")


