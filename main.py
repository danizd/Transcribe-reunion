import sys
import os
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

from src.utils import setup_logging, parse_filename, confirm_action
from src.audio_metadata import extract_metadata
from src.transcriber import transcribe_audio
from src.diarizer import diarize_audio
from src.merger import merge_transcription_diarization
from src.acta_generator import generate_acta
from src.md_builder import build_markdown


def main():
    if len(sys.argv) < 2:
        print("Uso: python main.py <archivo_mp3>")
        sys.exit(1)

    mp3_path = Path(sys.argv[1])

    if not mp3_path.exists():
        print(f"ERROR: El archivo no existe: {mp3_path}")
        sys.exit(1)

    if mp3_path.suffix.lower() != '.mp3':
        print(f"ADVERTENCIA: El archivo no es un MP3: {mp3_path}")

    logger = setup_logging()
    logger.info(f"Iniciando procesamiento de: {mp3_path}")

    filename_parsed = parse_filename(mp3_path.stem)
    if not filename_parsed:
        logger.warning("El nombre del archivo no sigue la convención.")
        print("\nEl nombre del archivo no sigue el patrón: [proyecto]_[tipo]_[aaaa]_[mm]_[dd].mp3")
        print("Se usará 'SinProyecto' como fallback.")
        filename_parsed = {
            'proyecto': 'SinProyecto',
            'tipo': 'interna',
            'fecha': datetime.now().strftime('%Y-%m-%d')
        }

    logger.info(f"Proyecto: {filename_parsed['proyecto']}, Tipo: {filename_parsed['tipo']}, Fecha: {filename_parsed['fecha']}")

    load_dotenv()

    fase = 1
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === FASE {fase}: Extracción de metadatos ===")
    logger.info(f"FASE {fase}: Extrayendo metadatos")
    metadata = extract_metadata(str(mp3_path))
    print(f"  Duración: {metadata.get('duration', 'N/A')}")
    print(f"  Tamaño: {metadata.get('size_mb', 'N/A')} MB")

    fase = 2
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === FASE {fase}: Transcripción con faster-whisper ===")
    logger.info(f"FASE {fase}: Transcribiendo audio")
    try:
        transcription_segments = transcribe_audio(str(mp3_path))
        print(f"  Segmentos transcritos: {len(transcription_segments)}")
        logger.info(f"Transcripción completada: {len(transcription_segments)} segmentos")
    except Exception as e:
        logger.error(f"Error en transcripción: {e}")
        print(f"  ERROR: {e}")
        sys.exit(1)

    fase = 3
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === FASE {fase}: Diarización con pyannote ===")
    logger.info(f"FASE {fase}: Diarizando audio")
    try:
        diarization_segments = diarize_audio(str(mp3_path))
        print(f"  Speakers identificados: {len(set(d.get('speaker', 'SPEAKER_??') for d in diarization_segments))}")
        logger.info(f"Diarización completada: {len(diarization_segments)} segmentos")
    except Exception as e:
        logger.error(f"Error en diarización: {e}")
        print(f"  ERROR: {e}")
        sys.exit(1)

    fase = 4
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === FASE {fase}: Fusión transcripción + diarización ===")
    logger.info(f"FASE {fase}: Fusionando transcripción y diarización")
    try:
        merged_transcription = merge_transcription_diarization(transcription_segments, diarization_segments)
        print(f"  Bloques de diálogo generados: {len(merged_transcription)}")
        logger.info(f"Fusión completada: {len(merged_transcription)} bloques")
    except Exception as e:
        logger.error(f"Error en fusión: {e}")
        print(f"  ERROR: {e}")
        sys.exit(1)

    fase = 5
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === FASE {fase}: Generación del acta con Ollama ===")
    logger.info(f"FASE {fase}: Generando acta")
    try:
        merged_text = "\n".join([f"[{block['timestamp']}] {block['speaker']}: {block['text']}" for block in merged_transcription])
        acta_sections = generate_acta(merged_text)
        print(f"  Acta generada correctamente")
        logger.info("Acta generada correctamente")
    except Exception as e:
        logger.error(f"Error en generación de acta: {e}")
        print(f"  ERROR: {e}")
        acta_sections = {
            'resumen': '[ERROR: No se pudo generar el resumen. Ollama no respondió o falló el timeout.]',
            'decisiones': '[ERROR: No se pudieron generar las decisiones.]',
            'tareas': '[ERROR: No se pudieron generar las tareas.]',
            'proximos': '[ERROR: No se pudieron generar los próximos pasos.]'
        }

    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === Generando archivo Markdown ===")
    logger.info("Generando archivo Markdown")
    try:
        output_path = build_markdown(
            metadata=metadata,
            proyecto=filename_parsed['proyecto'],
            tipo=filename_parsed['tipo'],
            fecha=filename_parsed['fecha'],
            archivo_original=mp3_path.name,
            acta_sections=acta_sections,
            transcription=merged_transcription
        )
        print(f"\n  ✓ Archivo generado: {output_path}")
        logger.info(f"Archivo Markdown guardado en: {output_path}")
    except Exception as e:
        logger.error(f"Error al generar Markdown: {e}")
        print(f"  ERROR: {e}")
        sys.exit(1)

    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] === PROCESAMIENTO COMPLETADO ===")


if __name__ == "__main__":
    main()
