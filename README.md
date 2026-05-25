# QUIKAPPV2

Procesador de PDFs para generar un archivo Excel consolidado usando FastAPI y Python.

## Descripción

Esta aplicación permite subir un PDF y obtener como respuesta un archivo `consolidado.xlsx` generado desde el contenido extraído del documento.

La API expone:

- `GET /` → muestra la interfaz web de subida.
- `POST /procesar` → recibe un PDF y devuelve el archivo Excel generado.
- `POST /feedback` → guarda una calificación del usuario.

## Requisitos

- Python 3.11+
- `pip`

## Configuración local

1. Clona el repositorio.
2. Crea y activa el entorno virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Instala las dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

4. Ejecuta la aplicación localmente:

   ```powershell
   python app.py
   ```

   o bien:

   ```powershell
   uvicorn app:app --host 127.0.0.1 --port 8000
   ```

5. Abre la URL en tu navegador:

   ```text
   http://127.0.0.1:8000
   ```

## Prueba del endpoint

### Desde la interfaz web

1. Abre `http://127.0.0.1:8000`
2. Sube tu PDF
3. Descarga el archivo `consolidado.xlsx`

### Desde la terminal

```powershell
curl.exe -i -F "file=@C:\ruta\de\tu\archivo.pdf" http://127.0.0.1:8000/procesar
```

Si quieres guardar la respuesta directamente en un archivo:

```powershell
curl.exe -F "file=@C:\ruta\de\tu\archivo.pdf" http://127.0.0.1:8000/procesar -o consolidado.xlsx
```

## Validación del procesamiento directo

También puedes probar la lógica interna del PDF sin pasar por la API:

```powershell
& .\.venv\Scripts\python.exe -c "
from pathlib import Path
import tempfile
from procesar_pdf import process_pdf

pdf = Path(r'C:\ruta\de\tu\archivo.pdf')
work = Path(tempfile.mkdtemp())
out = process_pdf(pdf, work)
print(out)
print(out.exists())
"
```

## Estructura del proyecto

- `app.py` → aplicación FastAPI y rutas HTTP
- `procesar_pdf.py` → lógica de extracción, procesamiento y generación del Excel
- `templates/index.html` → interfaz web de subida
- `requirements.txt` → dependencias del proyecto
- `Procfile` → comando de inicio para Railway
- `railway.json` → configuración de despliegue en Railway

## Despliegue en Railway

1. Conecta este repositorio a Railway.
2. Railway leerá `Procfile` o `railway.json` y ejecutará la app.
3. Asegúrate de que el servicio use el puerto proporcionado por Railway (`PORT`).

El comando de inicio usado es:

```text
uvicorn app:app --host 0.0.0.0 --port ${PORT}
```

## Notas importantes

- Los archivos temporales se guardan en la carpeta `runs/` y se limpian con una tarea diferida.
- Si el PDF no contiene tablas extraíbles, la API devolverá un error 500 con un mensaje claro.

## Solución de problemas

### El servidor no inicia

- Verifica que el entorno virtual esté activado.
- Confirma que `requirements.txt` esté instalado.
- Revisa que el puerto `8000` no esté ocupado.

### El endpoint devuelve error

- Verifica que el archivo realmente sea un PDF.
- Prueba primero el procesamiento directo con `process_pdf(...)`.
- Revisa si el PDF contiene tablas extraíbles.

## Autor

QUIKAPPV2
