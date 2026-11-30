import json
import pandas as pd
from google import genai
from dotenv import load_dotenv
from config import MODELO_GEMINI, PROMPT_EXTRACCION

def extraer_con_ia(ruta_pdf: str) -> pd.DataFrame:
    """Sube un PDF a Gemini, extrae los ítems en JSON y devuelve un DataFrame."""
    load_dotenv()
    client = genai.Client()

    print(f"Subiendo '{ruta_pdf}' a Gemini...")
    archivo_pdf = client.files.upload(file=ruta_pdf)

    try:
        print(f"Analizando documento con {MODELO_GEMINI}...")
        respuesta = client.models.generate_content(
            model=MODELO_GEMINI,
            contents=[archivo_pdf, PROMPT_EXTRACCION]
        )

        texto_limpio = (
            respuesta.text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )
        datos = json.loads(texto_limpio)
        return pd.DataFrame(datos)

    finally:
        client.files.delete(name=archivo_pdf.name)
        print("Archivo temporal eliminado de los servidores de Google.")