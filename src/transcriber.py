import os
import torch
from faster_whisper import WhisperModel
from dotenv import load_dotenv


load_dotenv()


def get_device():
    """
    Determina el dispositivo a usar (cuda o cpu).
    """
    device = os.getenv('WHISPER_DEVICE', 'cuda')
    if device == 'auto':
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
    return device


def transcribe_audio(audio_path):
    """
    Transcribe el audio usando faster-whisper.
    
    Retorna lista de segmentos con:
    - start: tiempo de inicio en segundos
    - end: tiempo de fin en segundos
    - text: texto transcrito
    """
    model_size = os.getenv('WHISPER_MODEL_SIZE', 'large-v3')
    language = os.getenv('WHISPER_LANGUAGE', 'es')
    compute_type = os.getenv('WHISPER_COMPUTE_TYPE', 'float16')
    device = get_device()
    
    print(f"  Cargando modelo: {model_size} en {device}")
    print(f"  Idioma: {language}, compute_type: {compute_type}")
    
    try:
        model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )
    except Exception as e:
        print(f"  Fallback: usando CPU")
        model = WhisperModel(
            model_size,
            device='cpu',
            compute_type='int8'
        )
    
    print(f"  Transcribiendo: {audio_path}")
    
    segments, info = model.transcribe(
        audio_path,
        language=language,
        beam_size=5,
        vad_filter=True,
        vad_parameters=dict(min_silence_duration_ms=500)
    )
    
    result_segments = []
    for segment in segments:
        result_segments.append({
            'start': segment.start,
            'end': segment.end,
            'text': segment.text.strip()
        })
    
    print(f"  Idioma detectado: {info.language} (prob: {info.language_probability:.2f})")
    
    return result_segments
