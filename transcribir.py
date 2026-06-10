import os
import sys
import subprocess
import time

try:
    import whisper
except ImportError:
    print("Error: La librería 'openai-whisper' no está instalada.")
    print("Por favor, instálela ejecutando: pip install openai-whisper")
    sys.exit(1)

def main():
    # Parse arguments or prompt interactively
    if len(sys.argv) < 3:
        print("==========================================================")
        print("   Herramienta de Transcripción de Video con Whisper      ")
        print("==========================================================")
        print("Uso CLI: python transcribir.py <ruta_video> <ruta_salida_md> [modelo_whisper]")
        print("Ejemplo: python transcribir.py \"notas\\video.mp4\" \"notas\\transcripcion.md\" base\n")
        
        video_path = input("Ingrese la ruta del archivo de video: ").strip().strip('"')
        output_path = input("Ingrese la ruta del archivo markdown de salida: ").strip().strip('"')
        model_name = input("Ingrese el modelo de Whisper a utilizar (tiny/base/small/medium/large) [default: base]: ").strip() or "base"
        
        if not video_path or not output_path:
            print("Error: Las rutas de entrada y salida son obligatorias.")
            sys.exit(1)
    else:
        video_path = sys.argv[1].strip().strip('"')
        output_path = sys.argv[2].strip().strip('"')
        model_name = sys.argv[3] if len(sys.argv) > 3 else "base"

    if not os.path.exists(video_path):
        print(f"Error: El archivo de video no existe en la ruta especificada: '{video_path}'")
        sys.exit(1)

    # Ensure output directory exists
    output_dir = os.path.dirname(os.path.abspath(output_path))
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    # Temporary audio path
    base_name = os.path.splitext(os.path.basename(video_path))[0]
    audio_path = os.path.join(output_dir, f"_temp_{base_name}_audio.wav")

    # Step 1: Extract Audio using ffmpeg
    print("\n[1/3] Extrayendo audio del video mediante ffmpeg...")
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        audio_path
    ]
    
    start_time = time.time()
    try:
        # Run ffmpeg silently
        subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"✔ Audio extraído con éxito en {time.time() - start_time:.2f} segundos.")
    except FileNotFoundError:
        print("Error: No se encontró 'ffmpeg' en el sistema. Asegúrese de tener ffmpeg instalado en el PATH.")
        sys.exit(1)
    except subprocess.CalledProcessError as e:
        print(f"Error al extraer audio: {e.stderr.decode('utf-8', errors='ignore')}")
        sys.exit(1)

    # Step 2: Load Whisper Model
    print(f"\n[2/3] Cargando modelo de Whisper '{model_name}' (puede demorar si se descarga por primera vez)...")
    model_start = time.time()
    try:
        model = whisper.load_model(model_name)
        print(f"✔ Modelo cargado en {time.time() - model_start:.2f} segundos.")
    except Exception as e:
        print(f"Error al cargar el modelo de Whisper: {e}")
        # Clean up audio
        if os.path.exists(audio_path):
            os.remove(audio_path)
        sys.exit(1)

    # Step 3: Run Transcription
    print(f"\n[3/3] Iniciando transcripción de '{audio_path}' en español...")
    transcribe_start = time.time()
    
    try:
        # Run transcription with progress on console
        result = model.transcribe(audio_path, language="es", verbose=True)
    except Exception as e:
        print(f"Error durante la transcripción: {e}")
        if os.path.exists(audio_path):
            os.remove(audio_path)
        sys.exit(1)

    duration = time.time() - transcribe_start
    print(f"✔ Transcripción completada en {duration/60:.2f} minutos.")

    # Step 4: Write Output Markdown
    print(f"\nGuardando transcripción en: '{output_path}'...")
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(f"# Transcripción de Video: {os.path.basename(video_path)}\n\n")
            f.write(f"* **Archivo original:** `{video_path}`\n")
            f.write(f"* **Modelo utilizado:** Whisper `{model_name}`\n")
            f.write(f"* **Tiempo de procesamiento:** {duration/60:.2f} minutos\n\n")
            f.write("## Contenido Transcrito\n\n")
            
            for segment in result.get("segments", []):
                start = segment["start"]
                text = segment["text"].strip()
                
                # Format timestamp as HH:MM:SS
                h = int(start // 3600)
                m = int((start % 3600) // 60)
                s = int(start % 60)
                
                time_str = f"[{h:02d}:{m:02d}:{s:02d}]"
                f.write(f"**{time_str}** {text}\n\n")
                
        print("✔ Archivo markdown guardado con éxito.")
    except Exception as e:
        print(f"Error al escribir el archivo de salida: {e}")
    finally:
        # Clean up temporary audio file
        if os.path.exists(audio_path):
            try:
                os.remove(audio_path)
                print("✔ Archivo de audio temporal eliminado.")
            except Exception as e:
                print(f"Advertencia: No se pudo eliminar el audio temporal: {e}")

if __name__ == "__main__":
    main()
