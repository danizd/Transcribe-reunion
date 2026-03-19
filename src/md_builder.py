import os
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv


load_dotenv()


def build_markdown(metadata, proyecto, tipo, fecha, archivo_original, acta_sections, transcription):
    """
    Construye el archivo Markdown final con el acta.
    
    Retorna la ruta del archivo generado.
    """
    output_base_dir = os.getenv('OUTPUT_BASE_DIR', './transcripciones')
    
    output_dir = Path(output_base_dir) / proyecto
    output_dir.mkdir(parents=True, exist_ok=True)
    
    fecha_formateada = fecha.replace('-', '')
    filename = f"{fecha}_{proyecto}_{tipo}.md"
    output_path = output_dir / filename
    
    timestamp_generado = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    duration = metadata.get('duration', '')
    
    md_content = f"""---
# Acta de Reunión — {proyecto} ({tipo})

| Campo        | Valor                          |
|--------------|--------------------------------|
| Fecha        | {fecha}                   |
| Tipo         | {tipo}            |
| Duración     | {duration}             |
| Participantes| [vacío — rellenar manualmente] |
| Archivo      | {archivo_original}          |
| Generado     | {timestamp_generado}   |

---

## 1. Resumen Ejecutivo
{acta_sections.get('resumen', 'No se mencionó información relevante.')}

---

## 2. Decisiones Tomadas
{acta_sections.get('decisiones', 'No se mencionó información relevante.')}

---

## 3. Tareas Pendientes
{acta_sections.get('tareas', 'No se mencionó información relevante.')}

---

## 4. Próximos Pasos / Siguiente Reunión
{acta_sections.get('proximos', 'No se mencionó información relevante.')}

---

## 5. Transcripción Completa

"""
    
    for block in transcription:
        md_content += f"[{block['timestamp']}] {block['speaker']}: {block['text']}\n\n"
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    return output_path
