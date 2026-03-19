import os
import json
import requests
from dotenv import load_dotenv


load_dotenv()


def generate_acta(transcription_text):
    """
    Genera las secciones del acta usando Ollama.
    
    Retorna dict con:
    - resumen: Resumen ejecutivo
    - decisiones: Decisiones tomadas
    - tareas: Tareas pendientes (formato tabla)
    - proximos: Próximos pasos
    """
    base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    model = os.getenv('OLLAMA_MODEL', 'llama3.1')
    timeout = int(os.getenv('OLLAMA_TIMEOUT', '300'))
    
    prompt = f"""Eres un asistente especializado en generar actas de reuniones.
Tu tarea es analizar la siguiente transcripción de una reunión y generar las secciones solicitadas del acta.

INSTRUCCIONES IMPORTANTES:
1. Responde SIEMPRE en el mismo idioma en que está la transcripción (español o gallego). NUNCA traduzcas.
2. Genera SOLO las secciones del acta (no repitas la transcripción).
3. Si no hay información suficiente para una sección, indica "No se mencionó información relevante."

---

TRANSCRIPCIÓN:
{transcription_text}

---

Genera el acta con las siguientes secciones:

## 1. RESUMEN EJECUTIVO
Proporciona un párrafo conciso (3-5 oraciones) resumiendo los temas principales tratados en la reunión.

## 2. DECISIONES TOMADAS
Lista numerada de todos los acuerdos y decisiones formales tomadas durante la reunión. Cada decisión debe ser clara y específica.

## 3. TAREAS PENDIENTES
Tabla markdown con el siguiente formato:
| Tarea | Responsable | Fecha límite | Estado |
|-------|------------|--------------|--------|
| [descripción de tarea] | [nombre o "Por asignar"] | [fecha o "Sin fecha"] | Pendiente |

## 4. PRÓXIMOS PASOS / SIGUIENTE REUNIÓN
Lista de acciones acordadas y, si se menciona, la fecha y hora de la próxima reunión.

---
Ahora genera el acta:"""

    print(f"  Enviando solicitud a Ollama ({base_url})")
    print(f"  Modelo: {model}, Timeout: {timeout}s")
    
    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "top_p": 0.9
                }
            },
            timeout=timeout
        )
        
        if response.status_code != 200:
            raise Exception(f"Error de Ollama: {response.status_code} - {response.text}")
        
        result = response.json()
        generated_text = result.get('response', '')
        
        print(f"  Respuesta recibida de Ollama")
        
    except requests.exceptions.Timeout:
        raise Exception(f"Timeout de {timeout}s al conectar con Ollama")
    except requests.exceptions.ConnectionError:
        raise Exception(f"No se pudo conectar a Ollama en {base_url}")
    except Exception as e:
        raise Exception(f"Error al llamar a Ollama: {e}")
    
    sections = parse_acta_response(generated_text)
    
    return sections


def parse_acta_response(text):
    """
    Parsea la respuesta de Ollama y extrae las secciones del acta.
    """
    sections = {
        'resumen': '',
        'decisiones': '',
        'tareas': '',
        'proximos': ''
    }
    
    current_section = None
    section_content = []
    
    lines = text.split('\n')
    
    for line in lines:
        line_stripped = line.strip()
        
        if 'RESUMEN EJECUTIVO' in line_stripped.upper():
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'resumen'
            section_content = []
        elif 'DECISIONES TOMADAS' in line_stripped.upper():
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'decisiones'
            section_content = []
        elif 'TAREAS PENDIENTES' in line_stripped.upper():
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'tareas'
            section_content = []
        elif 'PRÓXIMOS PASOS' in line_stripped.upper() or 'SIGUIENTE REUNIÓN' in line_stripped.upper():
            if current_section and section_content:
                sections[current_section] = '\n'.join(section_content).strip()
            current_section = 'proximos'
            section_content = []
        else:
            if current_section:
                section_content.append(line)
    
    if current_section and section_content:
        sections[current_section] = '\n'.join(section_content).strip()
    
    for key in sections:
        if not sections[key]:
            sections[key] = "No se mencionó información relevante."
    
    return sections
