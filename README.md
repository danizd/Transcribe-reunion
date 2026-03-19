<<<<<<< HEAD
# Transcribe-reunion
=======
# Sistema de Transcripción de Reuniones

Sistema automático de transcripción y generación de actas de reuniones que convierte archivos MP3 en documentos Markdown estructurados.

## Requisitos Previos

### 1. Python 3.10+ con entorno virtual
```cmd
python -m venv venv
venv\Scripts\activate
```

### 2. CUDA Toolkit (opcional, para aceleración GPU)
- Descargar de: https://developer.nvidia.com/cuda-downloads
- Requiere NVIDIA GPU compatible

### 3. Ollama instalado y ejecutándose
- Descargar de: https://ollama.ai
- Debe estar corriendo en el servidor configurado

### 4. Cuenta en HuggingFace
- Token personal necesario para pyannote.audio
- Obtener en: https://huggingface.co/settings/tokens

## Instalación

### Paso 1: Crear entorno virtual
```cmd
python -m venv venv
```

### Paso 2: Activar entorno virtual
```cmd
venv\Scripts\activate
```

### Paso 3: Instalar dependencias
```cmd
pip install -r requirements.txt
```

### Paso 4: Obtener token de HuggingFace
1. Ir a https://huggingface.co/settings/tokens
2. Crear nuevo token con permisos de lectura
3. Copiar el token (formato: hf_xxxxxxxxxxxxxxxxxxxxxxxx)

### Paso 5: Configurar archivo .env
Copiar `.env.example` a `.env` y completar los valores:

```env
# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# faster-whisper
WHISPER_MODEL_SIZE=large-v3
WHISPER_LANGUAGE=es
WHISPER_DEVICE=cuda
WHISPER_COMPUTE_TYPE=float16

# pyannote
PYANNOTE_HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxx
PYANNOTE_MIN_SPEAKERS=1
PYANNOTE_MAX_SPEAKERS=6

# Rutas
OUTPUT_BASE_DIR=./transcripciones

# Timeout para Ollama (segundos)
OLLAMA_TIMEOUT=300
```

## Uso

### Arrastrar y soltar (Drag & Drop)

1. Asegurarse de que el entorno virtual está activado
2. Renombrar el archivo MP3 siguiendo la convención de nombres
3. Arrastrar el archivo(s) MP3 sobre `transcribe.bat`

### Convención de nombre de archivo

El archivo MP3 debe nombrarse siguiendo este patrón:

```
[proyecto]_[tipo]_[aaaa]_[mm]_[dd].mp3
```

Donde:
- `[proyecto]`: nombre del proyecto sin espacios (ej: MiclanNotes, CLUster01, Interna)
- `[tipo]`: "interna" o "externa"
- `[aaaa][mm][dd]`: fecha en formato ISO

### Ejemplos válidos

```
MiclanNotes_interna_2026_03_19.mp3
CLUster01_externa_2026_02_10.mp3
Interna_externa_2026_01_15.mp3
```

## Estructura de salida

Los archivos Markdown se generan en:
```
transcripciones/[proyecto]/[aaaa-mm-dd]_[proyecto]_[tipo].md
```

Cada archivo incluye:
1. Resumen Ejecutivo
2. Decisiones Tomadas
3. Tareas Pendientes (tabla)
4. Próximos Pasos
5. Transcripción Completa

## Solución de problemas

### Error: "No module named 'dotenv'"
```cmd
pip install python-dotenv
```

### Error: "CUDA not available"
Cambiar en .env:
```
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
```

### Error: "Connection refused" con Ollama
Verificar que Ollama está ejecutándose:
```cmd
ollama serve
```

### Error: Token de HuggingFace
Asegurarse de que el token en PYANNOTE_HF_TOKEN es válido y tiene permisos de lectura.
>>>>>>> d4393a0 (Primer commit)
