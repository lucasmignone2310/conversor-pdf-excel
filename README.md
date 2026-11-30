# Conversor Multiformato: PDF a Excel y Word (v4.0)

Aplicación de escritorio con interfaz gráfica en Python diseñada con una **arquitectura modular (Pipeline)** para extraer tablas e información de archivos PDF —nativos o escaneados— y exportarlos a Excel (`.xlsx`) o Word (`.docx`).

Combina extracción inteligente mediante **Google Gemini API** con un motor **Offline (OCR)** de respaldo automático ante fallos de red o disponibilidad.

## Arquitectura y Flujo de Datos

El proyecto separa las responsabilidades en tres capas independientes (**Orquestador**, **Extractores** y **Exportadores**) conectadas mediante un `DataFrame` de Pandas como estructura estándar:

```mermaid
flowchart TD
    A[📄 Archivo PDF] --> B[🖥️ Orquestador - main.py / Tkinter]
    B --> C{Modo seleccionado}

    C -->|IA - Recomendado| D[extractores/ia.py<br/>Gemini API + JSON]
    C -->|Offline| E[extractores/offline.py<br/>img2table + Tesseract OCR]
    C -->|Digital Rápido| F[pdfplumber]

    D -.->|Error 503 / Sin conexión<br/>Fallback automático| E

    D --> G[(Pandas DataFrame)]
    E --> G
    F --> G

    G --> H[exportadores/excel.py]
    H --> I[📊 Archivo .xlsx]
```

### Estructura del proyecto

```text
conversor-pdf-excel/
├── main.py                 # Interfaz gráfica (Tkinter), orquestación y manejo de fallback
├── config.py               # Configuración centralizada (modelo de Gemini y prompt genérico)
├── extractores/
│   ├── __init__.py
│   ├── ia.py               # Extracción multipágina con Gemini API y limpieza remota (try/finally)
│   └── offline.py          # Extracción de tablas escaneadas sin internet (img2table + Tesseract)
└── exportadores/
    ├── __init__.py
    └── excel.py            # Exportación a .xlsx con validación de extensión
```

## Características principales

- **Tres modos de extracción para Excel:**
  - **Modo IA (Gemini):** Analiza PDFs escaneados o complejos de múltiples páginas sin depender de bordes de tabla, ignora membretes/encabezados repetidos y devuelve datos estructurados en JSON.
  - **Modo Offline (OCR):** Detecta y extrae tablas de documentos escaneados de forma 100% local utilizando `img2table` y `Tesseract-OCR`.
  - **Modo Digital Rápido:** Extrae tablas o texto de PDFs nativos mediante `pdfplumber`.
- **Resiliencia (Fallback automático):** Si el Modo IA falla por falta de conexión o saturación temporal de la API (`503 UNAVAILABLE`), la aplicación ofrece continuar automáticamente con el Modo Offline.
- **Limpieza garantizada:** Utiliza bloques `try / finally` para eliminar siempre el archivo PDF temporal de los servidores de Google al finalizar o ante un error.
- **Conversión a Word:** Convierte PDFs nativos manteniendo diseño (`pdf2docx`) o escaneados mediante OCR (`PyMuPDF` + `pytesseract`).

## Tecnologías utilizadas

- **Python 3.11**
- **Google GenAI SDK (`google-genai`):** Extracción multimodal de documentos con `gemini-3.5-flash-lite`.
- **python-dotenv:** Gestión segura de variables de entorno (`.env`).
- **img2table + Tesseract-OCR:** Detección y extracción offline de tablas en PDFs escaneados.
- **pandas & openpyxl:** Normalización tabular y exportación a `.xlsx`.
- **Tkinter:** Interfaz gráfica de escritorio.
- **pdfplumber, pdf2docx, PyMuPDF (`fitz`) & python-docx:** Procesamiento de PDFs nativos y exportación a Word.

## Cómo preparar el entorno local (Desarrolladores)

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/lucasmignone2310/conversor-pdf-excel.git](https://github.com/lucasmignone2310/conversor-pdf-excel)
   cd conversor-pdf-excel
   ```
2. Instalar [Tesseract-OCR](https://github.com/UB-Mannheim/tesseract/wiki) en Windows (incluyendo el paquete de idioma español `spa`) en `C:\Program Files\Tesseract-OCR\`.
3. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
4. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
5. Crear un archivo `.env` en la raíz del proyecto con tu clave de Google AI Studio:
   ```env
   GEMINI_API_KEY=tu_api_key_aqui
   ```
6. Ejecutar la aplicación:
   ```bash
   python main.py
   ```
