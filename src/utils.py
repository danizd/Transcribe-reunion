import os
import re
import logging
from pathlib import Path
from datetime import datetime


def setup_logging():
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger(__name__)
    logger.info(f"Log inicializado: {log_file}")
    return logger


def parse_filename(filename):
    """
    Parsea el nombre del archivo siguiendo el patrón:
    [proyecto]_[tipo]_[aaaa]_[mm]_[dd].mp3
    
    Retorna dict con keys: proyecto, tipo, fecha (aaaa-mm-dd)
    Retorna None si no coincide el patrón.
    """
    pattern = r'^([a-zA-Z0-9]+)_(interna|externa)_(\d{4})_(\d{2})_(\d{2})$'
    match = re.match(pattern, filename, re.IGNORECASE)
    
    if not match:
        return None
    
    proyecto, tipo, año, mes, dia = match.groups()
    
    return {
        'proyecto': proyecto,
        'tipo': tipo.lower(),
        'fecha': f"{año}-{mes}-{dia}"
    }


def confirm_action(message):
    """
    Pide confirmación al usuario.
    Retorna True si el usuario confirma, False en caso contrario.
    """
    response = input(f"{message} (s/n): ").strip().lower()
    return response in ['s', 'si', 'y', 'yes']


def format_duration(seconds):
    """
    Formatea segundos a HH:MM:SS
    """
    if seconds is None:
        return ""
    
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def get_output_dir(proyecto, base_dir):
    """
    Retorna la ruta del directorio de salida para un proyecto.
    """
    output_path = Path(base_dir) / proyecto
    output_path.mkdir(parents=True, exist_ok=True)
    return output_path
