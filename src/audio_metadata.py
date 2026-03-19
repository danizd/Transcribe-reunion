import os
from pathlib import Path
from mutagen.mp3 import MP3
from src.utils import format_duration


def extract_metadata(audio_path):
    """
    Extrae metadatos del archivo MP3.
    
    Retorna dict con:
    - duration: duración en formato HH:MM:SS
    - size_mb: tamaño en MB
    - duration_seconds: duración en segundos (raw)
    """
    path = Path(audio_path)
    
    if not path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {audio_path}")
    
    size_bytes = path.stat().st_size
    size_mb = round(size_bytes / (1024 * 1024), 2)
    
    duration_seconds = None
    duration_formatted = ""
    
    try:
        audio = MP3(str(path))
        if audio.info.length:
            duration_seconds = audio.info.length
            duration_formatted = format_duration(duration_seconds)
    except Exception as e:
        print(f"  Advertencia: No se pudo extraer duración con mutagen: {e}")
        duration_seconds = None
        duration_formatted = ""
    
    return {
        'duration': duration_formatted,
        'duration_seconds': duration_seconds,
        'size_mb': size_mb
    }
