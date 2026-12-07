# Edición de videos – M&R Locksmith Solutions

Programas para editar los reels de la cerrajería M&R (Tampa, FL · (813) 577-9983).

## Estilos

| Estilo | Archivo | Cómo se ve |
|---|---|---|
| 1 | `scripts/estilo1_karaoke.py` | Subtítulos de 2–3 palabras, la palabra que se dice va en recuadro naranja. Igual al video modelo. |
| 2 | `scripts/estilo2_palabra.py` | Una palabra grande a la vez con rebote, zoom + destello en palabras clave, título naranja al inicio, barra de progreso arriba. |

Los dos llevan la gaita de fondo (baja mientras hablan, sube en el cierre) y el cierre con el logo oficial,
"Cerrajería automotriz · Residencial · Comercial", "Tampa, FL" y "¡Llámanos hoy! (813) 577-9983".

## Archivos que NO están en GitHub (el repositorio es público)

Poner en `edicion-videos/assets/` (o indicar la carpeta con la variable `MR_ASSETS`):

- `logo_official.png` – logo M&R 24/7 sin fondo (el relleno negro de las letras se conserva).
- `gaita_fondo.mp3` – gaita sin voces, separada del video modelo `MR_ford_F150_gaita.mp4`.

Si se pierden: pedir a Dreisser el logo (PNG fondo negro) y el video modelo; quitar el fondo negro
exterior con relleno desde los bordes, y separar la música con `separate_stems` de Higgsfield (modo `two`, usar `no_vocals`).

## Pasos para un video nuevo

1. Pedir el video en **calidad original** (los que llegan por chat vienen a 464×832).
2. Sacar el audio: `ffmpeg -i VIDEO.mov -vn -ac 1 -ar 16000 audio.mp3`
3. Transcribir con tiempos por palabra. Aquí no se puede descargar el modelo (huggingface bloqueado),
   así que se usa el sandbox de Higgsfield: `media_upload` del mp3 → en `sandbox_exec` correr
   `faster_whisper` (modelo `small`, `language='es'`, `word_timestamps=True`).
4. Crear `words.json`: lista `[inicio, fin, "PALABRA"]` en MAYÚSCULAS. Corregir lo que entiende mal
   (ej. "MIR LOX MISOLUS" → `M&R`, `LOCKSMITH`, `SOLUTIONS`; "Superduri" → `SUPER DUTY`). Ver `scripts/ejemplo_words.json`.
5. Renderizar:
   - Estilo 1: `python3 scripts/estilo1_karaoke.py VIDEO.mov words.json salida.mp4`
   - Estilo 2: `python3 scripts/estilo2_palabra.py VIDEO.mov words.json salida.mp4 "TÍTULO|LÍNEA 2" "PALABRA1,PALABRA2"`
6. Revisar fotogramas y enviar el mp4 como archivo descargable.

Requisitos: `ffmpeg`, Python 3 con Pillow, fuentes Inter en `/usr/share/fonts/opentype/inter/`.
Alternar estilo 1 y 2 para que el perfil no se vea repetido.
