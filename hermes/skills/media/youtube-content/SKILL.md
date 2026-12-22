---
name: youtube-content
description: "Vídeos a transcripción y análisis (YouTube, reels)."
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [YouTube, Video, Transcripts, Media]
    related_skills: []
---

# YouTube Content Tool

## When to use

Use when the user shares a video link, asks to summarize a video, requests a transcript, or wants to extract and reformat content from any video — YouTube, but also an Instagram reel, TikTok or X clip.

También cuando el vídeo no lleva transcripción (o no es de YouTube): se descarga, se transcribe el audio con `whisper` y se miran fotogramas sueltos con visión. Ver «Vídeos fuera de YouTube».

Extract transcripts from YouTube videos and convert them into useful formats.

## Setup

Use `terminal` with the Python from a PM-prepared Hermes source checkout. The
`youtube` extra declares the helper's dependency; do not install packages into
Hermes with raw pip or project-discovering `uv run`.

From that checkout, first follow the isolated development-home setup in
[Package Management](https://hermes-agent.nousresearch.com/docs/reference/package-management#developer-workflow),
then prepare the extra and reactivate before running the helper:

```bash
source ./activate
python -c "import pm; pm.sync_venv(['youtube'], explicit=True)"
source ./activate
python -c "import youtube_transcript_api; print(youtube_transcript_api.__file__)"
```

On Windows, use `. .\activate.ps1` instead of `source ./activate`. If the terminal
runs on a different host or in a sandbox, use an explicitly isolated helper
environment there, not the agent's production environment. Run every command
below with the interpreter whose import check succeeded.

## Helper Script

`SKILL_DIR` is the directory containing this SKILL.md file. The script accepts any standard YouTube URL format, short links (youtu.be), shorts, embeds, live links, or a raw 11-character video ID.

```bash
# JSON output with metadata
python SKILL_DIR/scripts/fetch_transcript.py "https://youtube.com/watch?v=VIDEO_ID"

# Plain text (good for piping into further processing)
python SKILL_DIR/scripts/fetch_transcript.py "URL" --text-only

# With timestamps
python SKILL_DIR/scripts/fetch_transcript.py "URL" --timestamps

# Specific language with fallback chain
python SKILL_DIR/scripts/fetch_transcript.py "URL" --language tr,en
```

## Output Formats

After fetching the transcript, format it based on what the user asks for:

- **Chapters**: Group by topic shifts, output timestamped chapter list
- **Summary**: Concise 5-10 sentence overview of the entire video
- **Chapter summaries**: Chapters with a short paragraph summary for each
- **Thread**: Twitter/X thread format — numbered posts, each under 280 chars
- **Blog post**: Full article with title, sections, and key takeaways
- **Quotes**: Notable quotes with timestamps

### Example — Chapters Output

```
00:00 Introduction — host opens with the problem statement
03:45 Background — prior work and why existing solutions fall short
12:20 Core method — walkthrough of the proposed approach
24:10 Results — benchmark comparisons and key takeaways
31:55 Q&A — audience questions on scalability and next steps
```

## Vídeos fuera de YouTube (reels, TikTok, X)

### Reels de Instagram: la descripción primero

En un reel público la descripción suele traer el guion entero (el autor copia allí lo que dice el
vídeo). Leerla antes de descargar ahorra la descarga y el whisper:

```python
goto_url("https://www.instagram.com/reel/<ID>/")   # solo el ID: quitar ?cnvx=, ?jplx=, ?avpt=
wait_for_load(); time.sleep(8)
print(js("(document.querySelector('meta[property=\"og:description\"]')||{}).content || ''"))
```

`og:description` viene como `N likes, M comments - usuario on <fecha>: "<texto>"`; ahí están autor,
fecha y texto. Si la descripción sale truncada, el `document.body.innerText` de la misma página suele
 traerla completa. Solo si falta el texto (reel sin descripción, o privado) se pasa a `yt-dlp`.

**Cuando el usuario dice «analiza esto» sobre un reel de negocio no pide transcripción: pide
veredicto.** Se lee la descripción, se comprueba la aritmética que propone (precio × margen → unidades
necesarias al día) y se contesta qué es verdad, qué se calla y si le sirve a Jorge — el criterio de
`producto`. Resumir el vídeo sin evaluarlo no contesta lo que preguntó.

Cuando el vídeo llega como enlace y no hay subtítulos:

```bash
# 1. Descargar. Un venv propio evita el binario suelto de GitHub, que puede quedar fuera del
#    escaneo de seguridad del gateway por tamaño.
/usr/bin/python3 -m venv ~/.hermes/cache/scratch/ytvenv
~/.hermes/cache/scratch/ytvenv/bin/pip install -q yt-dlp
~/.hermes/cache/scratch/ytvenv/bin/yt-dlp --no-warnings -o "reel/%(id)s.%(ext)s" "<URL>"

# 2. Metadatos primero: el título y la descripción suelen nombrar lo que sale en el vídeo
#    (una skill, una herramienta, un repo). Muchas veces ahorran la transcripción entera.
.../yt-dlp --skip-download --print "%(uploader)s | %(duration)s s | %(description)s" "<URL>"

# 3. Audio → texto
ffmpeg -v error -y -i reel/<id>.mp4 -vn -ac 1 -ar 16000 audio.wav
whisper audio.wav --model base --language es --output_format txt --output_dir . --fp16 False

# 4. Fotogramas para ver el diseño, no solo oírlo
ffmpeg -v error -i reel/<id>.mp4 -vf "fps=1/4,scale=360:-1" frames/f_%02d.jpg
```

- Los reels públicos de Instagram bajan sin cuenta con `yt-dlp`; si pide login, es que la cuenta es privada.
- Con 60 s de audio, `--model base` tarda un minuto en CPU y basta para saber de qué habla. Lanzarlo en
  segundo plano mientras se leen los metadatos y se montan los fotogramas.
- Los fotogramas se montan en una rejilla (4×3) y se miran de una vez: ahí aparecen los textos en
  pantalla, las URLs y el nombre del recurso que el audio pronuncia mal.
- Si el usuario manda el vídeo como archivo y supera el límite de la plataforma, pedirle el enlace: es
  más fiable que recomprimir y no pierde detalle.

## Notas de voz que llegan por chat

Los audios de WhatsApp/Telegram no son vídeos, pero el problema es el mismo y la trampa es peor:
el transcriptor de la plataforma puede **traducir** en vez de transcribir, y el español de Cuba sale
como un inglés roto («a thousand years since he has no experience»). Resumir eso es inventar.

1. **Inventariar**: `ls -lt ~/.hermes/cache/audio/` y `ffprobe -show_entries format=duration`. El
   usuario manda varios en mensajes separados; contar los ficheros antes de responder evita analizar
   uno de tres.
2. **Si el texto pegado se lee como inglés defectuoso de un discurso en español, se descarta.** No se
   cita, no se resume, no se parafrasea.
3. **Transcribir en local, en español y con modelo grande**:

```bash
~/.local/bin/whisper ~/.hermes/cache/audio/<f>.ogg \\
  --model ~/.cache/whisper/large-v3-turbo.pt --language Spanish --task transcribe \\
  --output_format txt --output_dir /tmp/tr --fp16 False --threads 4
```

`base` no aguanta acento ni ruido de teléfono. `large-v3-turbo` tarda unos minutos de CPU por cada dos
minutos de audio: lanzarlo en segundo plano con notificación en vez de bloquear el turno, y mientras
tanto responder a lo que sí es seguro.
4. **Citar solo lo que dice la transcripción local**, y si una frase queda confusa decirlo. Cuando el
   resumen anterior salió de una traducción mala, corregirlo de forma explícita al entregar el bueno.

## Workflow

1. **Fetch** the transcript using `terminal` and the prepared Python with `--text-only --timestamps`.
2. **Validate**: confirm the output is non-empty and in the expected language. If empty, retry without `--language` to get any available transcript. If still empty, tell the user the video likely has transcripts disabled.
3. **Chunk if needed**: if the transcript exceeds ~50K characters, split into overlapping chunks (~40K with 2K overlap) and summarize each chunk before merging.
4. **Transform** into the requested output format. If the user did not specify a format, default to a summary.
5. **Verify**: re-read the transformed output to check for coherence, correct timestamps, and completeness before presenting.

## Error Handling

- **Transcript disabled**: tell the user; suggest they check if subtitles are available on the video page.
- **Private/unavailable video**: relay the error and ask the user to verify the URL.
- **No matching language**: retry without `--language` to fetch any available transcript, then note the actual language to the user.
- **Dependency missing**: repeat PM preparation and reactivation above, then verify the helper uses that Python. Do not repair the selected generation with pip.
