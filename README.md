# Transcripción Automática de Videos (Whisper)

Este módulo contiene el script y las instrucciones utilizadas para transcribir videos y audios de reuniones de trabajo de forma automatizada. Se ha estructurado como un activo reutilizable de propósito general para cualquier flujo de trabajo que requiera procesar registros multimedia de reuniones y generar minutas documentadas con marcas de tiempo.

---

## 🛠 Requisitos de Entorno

El script requiere de las siguientes herramientas instaladas en el sistema:

1. **Python 3.8 o superior** (probado y verificado con Python 3.12.10).
2. **FFmpeg** configurado en las variables de entorno (`PATH`) para la extracción y procesamiento de audio.
3. **PyTorch** y dependencias de procesamiento de audio de Python.

### Instalación de Dependencias

Instale la librería Whisper oficial de OpenAI ejecutando:
```bash
pip install openai-whisper
```

*Nota: La librería genera automáticamente la descarga de los modelos de Whisper cuando se ejecutan por primera vez (almacenándolos en la caché del usuario).*

---

## ⚙ ¿Cómo Funciona el Script?

1. **Extracción**: El script invoca `ffmpeg` para extraer la pista de audio del video en formato nativo de Whisper (`WAV, PCM 16-bit, 16kHz, mono`). Esto acelera drásticamente el procesamiento y evita sobrecargar la memoria.
2. **Procesamiento**: Carga el modelo Whisper indicado (por defecto `base`, el cual ofrece un balance óptimo entre velocidad y precisión en español sobre CPU).
3. **Escritura**: Procesa el audio por segmentos temporales y escribe un archivo de salida en formato Markdown (`.md`) con marcas de tiempo formateadas en `[HH:MM:SS]`.
4. **Limpieza**: Remueve el archivo de audio temporal generado para liberar espacio en disco.

---

## 🚀 Instrucciones de Uso

### Opción 1: Ejecución por Línea de Comandos (Recomendado)
Pase las rutas directamente al ejecutar el script en la consola:

```bash
python transcribir.py "ruta\del\video.mp4" "ruta\de\salida.md" [modelo_whisper]
```

* **`ruta\del\video.mp4`**: Ubicación del video de origen.
* **`ruta\de\salida.md`**: Ubicación del archivo de texto markdown donde se guardará la transcripción.
* **`[modelo_whisper]`** *(Opcional)*: Tamaños disponibles: `tiny`, `base` (por defecto), `small`, `medium`, `large`.

#### Ejemplo de Ejecución:
```bash
python transcribir.py "reuniones\video_reunion.mp4" "notas\transcripcion_reunion.md" base
```

### Opción 2: Modo Interactivo
Si ejecuta el script sin argumentos, este le solicitará ingresar los datos paso a paso en la consola:

```bash
python transcribir.py
```
*Siga las indicaciones en pantalla.*
