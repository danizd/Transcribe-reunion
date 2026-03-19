import os
from dotenv import load_dotenv
from pyannote.audio import Pipeline


load_dotenv()


def diarize_audio(audio_path):
    """
    Realiza la diarización del audio usando pyannote.audio.
    
    Retorna lista de segmentos con:
    - start: tiempo de inicio en segundos
    - end: tiempo de fin en segundos
    - speaker: speaker_id (SPEAKER_00, SPEAKER_01, etc.)
    """
    hf_token = os.getenv('PYANNOTE_HF_TOKEN')
    if not hf_token:
        raise ValueError("No se ha configurado PYANNOTE_HF_TOKEN en .env")
    
    min_speakers = int(os.getenv('PYANNOTE_MIN_SPEAKERS', '1'))
    max_speakers = int(os.getenv('PYANNOTE_MAX_SPEAKERS', '6'))
    
    print(f"  Cargando pipeline de diarización")
    print(f"  Min/Max speakers: {min_speakers}/{max_speakers}")
    
    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        use_auth_token=hf_token
    )
    
    print(f"  Ejecutando diarización en: {audio_path}")
    
    diarization = pipeline(
        audio_path,
        min_speakers=min_speakers,
        max_speakers=max_speakers
    )
    
    segments = []
    for turn, _, speaker in diarization.itertracks(yield_label=True):
        segments.append({
            'start': turn.start,
            'end': turn.end,
            'speaker': speaker
        })
    
    unique_speakers = set(s['speaker'] for s in segments)
    print(f"  Speakers identificados: {len(unique_speakers)}")
    for spk in sorted(unique_speakers):
        print(f"    - {spk}")
    
    return segments
