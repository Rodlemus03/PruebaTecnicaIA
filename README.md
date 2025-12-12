# Monitoreo de Radio Online con Transcripción y Búsqueda Vectorial (Prueba Técnica – IA)

Este proyecto implementa un **pipeline extremo a extremo** para procesar el contenido de una **radio online en vivo**: captura de audio desde un stream, transcripción automática en español, almacenamiento con metadatos, generación de embeddings e indexación vectorial, y búsquedas por **keywords** y **búsqueda semántica** (vectorial).

El objetivo es cumplir los requisitos del caso práctico de la prueba técnica, demostrando el flujo completo:

**ingesta → transcripción → almacenamiento → indexación → búsqueda**

---

## Características principales

1. Captura de audio desde un stream de radio online durante un intervalo configurable.
2. Transcripción local en español mediante Whisper (modelo gratuito, sin APIs de pago).
3. Almacenamiento estructurado:
   - Transcripción completa y segmentos en archivos JSON.
   - Metadatos y texto transcrito en una base de datos SQLite.
4. Generación de embeddings de texto con SentenceTransformers (`all-MiniLM-L6-v2`).
5. Indexación vectorial local mediante FAISS.
6. Búsqueda por palabra clave (coincidencia literal).
7. Búsqueda semántica basada en similitud vectorial.
8. Ejecución completa por consola mediante un menú interactivo.
9. Funcionamiento autónomo usando FFmpeg local incluido en el proyecto (o FFmpeg del sistema).

---

## Link de radio para pruebas

Coloca aquí un **stream directo de audio** (mp3 / aac / m3u8):

**RADIO_STREAM_URL_EJEMPLO:**  
`https://playerservices.streamtheworld.com/api/livestream-redirect/CADENASER.mp3`



> Importante: debe ser un stream directo de audio, no una página web con reproductor.

---

## Video de demostración

`https://youtu.be/ug31lmSHSsg`

---

## Repositorio del proyecto

`https://github.com/Rodlemus03/PruebaTecnicaIA`

---

## Arquitectura del proyecto

text
project_root/
│
├── data/
│   ├── audio/              # Audios capturados desde radio o archivos
│   ├── transcripts/        # Transcripciones en formato JSON
│   └── transcripts.db      # Base de datos SQLite (metadatos + texto)
│
├── vector_index/
│   ├── faiss.index         # Índice vectorial FAISS
│   └── metadata.json       # Metadata de segmentos indexados
│
├── ffmpeg/
│   ├── ffmpeg.exe
│   ├── ffplay.exe
│   └── ffprobe.exe
│
├── src/
│   ├── __init__.py
│   ├── stream_capture.py        # Captura audio desde stream online
│   ├── asr_service.py           # Whisper local + configuración FFmpeg
│   ├── transcript_repository.py # JSON + SQLite
│   ├── embeddings_service.py    # Embeddings (SentenceTransformers)
│   ├── vector_index.py          # FAISS + metadata (robusto)
│   └── search_engine.py         # Keyword search + semantic search
│
├── scripts/                     # Scripts CLI opcionales
│   ├── capture_radio.py
│   ├── transcribe_file.py
│   ├── index_transcripts.py
│   └── search_cli.py
│
├── main.py                  # Menú de consola (pipeline completo)
├── requirements.txt
└── README.md

## Requisitos

Python 3.10 o superior

Pip actualizado

Sistema operativo Windows, macOS o Linux

Memoria RAM recomendada: 2 GB o más

## INSTALACION
pip install -r requirements.txt

FFmpeg ya se encuentra en el sistema, estan incluidos los exe.

## Uso (Menú de consola)

Ejecutar el sistema:

python main.py

Opciones disponibles:

1. Capturar audio de radio y transcribir

2. Indexar transcripciones en el índice vectorial

3. Buscar por palabra clave

4. Buscar de forma semántica

5. Salir

## Flujo recomendado (end-to-end)

# Captura y transcripción

1. Ingesta de audio desde radio online.

2. Transcripción automática en español.

3. Guardado de JSON + registro en SQLite.

# Indexación

1. Generación de embeddings por segmento.

2. Inserción en índice FAISS.

3. Almacenamiento de metadata.

# Búsqueda

1. Keyword search sobre texto completo.

2. Semantic search sobre segmentos vectorizados.

## Busquedas

# Búsqueda por palabra clave

1. Coincidencias literales (case-insensitive) sobre el texto transcrito.

2. Resultados con fragmentos (snippets) y metadatos.

3 Búsqueda semántica

1. Usa embeddings generados con SentenceTransformers.

2. Recupera segmentos relacionados aunque no coincidan literalmente las palabras.

3. Ordena resultados por score de similitud.

## Modelos utilizados
# ASR (Reconocimiento de Voz)

1. Whisper (ejecución local).

2. Modelo utilizado: tiny.

3. No requiere servicios externos ni APIs de pago.

# Embeddings

1. sentence-transformers/all-MiniLM-L6-v2.

2. Modelo gratuito para generación de embeddings semánticos.

# Índice vectorial

1. FAISS (faiss-cpu).

2. Similaridad coseno usando embeddings normalizados.

## Decisiones técnicas

1. SQLite como base de datos ligera y sin dependencias externas.

2. JSON para preservar estructura completa de los segmentos generados por Whisper.

3. FAISS como solución local y eficiente para búsqueda vectorial.

4. Indexación por segmentos para mejorar la precisión de resultados.

5. Arquitectura modular con separación clara de responsabilidades.

## Limitaciones conocidas

1. Whisper tiny prioriza velocidad sobre precisión.

2. El ruido o música fuerte en el stream puede afectar la transcripción.

3. La primera ejecución puede descargar el modelo de embeddings.

4. La solución está orientada a evaluación técnica, no a producción a gran escala.

## Contacto

# Correo: rodlemus03@gmail.com

# Teléfono: 30426422
# Nombre: Mauricio Lemus
