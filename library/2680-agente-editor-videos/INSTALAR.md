# Agente editor de videos — instalación

Skill para Claude Code que cubre todo el proceso de edición: cortar silencios y
errores, unir clips, optimizar peso, montar motion graphics y convertir una clase
en vivo en un curso.

## 1. Instalar la skill
Copia esta carpeta completa a tu carpeta de skills:

```bash
cp -R agente-editor-videos ~/.claude/skills/
```

Reinicia Claude Code. Comprueba que aparece escribiendo `/agente-editor-videos`.

## 2. Requisitos

| Qué | Para qué | Cómo instalarlo |
|---|---|---|
| **ffmpeg** (con ffprobe) | Todo. Es imprescindible. | `brew install ffmpeg` · Windows: [ffmpeg.org](https://ffmpeg.org/download.html) |
| **Python 3.10+** | Los helpers | Suele venir en macOS. Verifica: `python3 --version` |
| `requests`, `numpy`, `soundfile` | Transcribir y cortar | `pip3 install requests numpy soundfile` |
| **Node + npx** | Solo para motion graphics (Remotion) | [nodejs.org](https://nodejs.org) |

Comprueba que todo está:
```bash
ffmpeg -version | head -1 && python3 -c "import requests, numpy, soundfile; print('python ok')"
```

## 3. Tus API keys

Crea un archivo `.env` **en la carpeta de tu proyecto de video** (no dentro de la skill):

```bash
ELEVENLABS_API_KEY=tu_key
```

**ElevenLabs** → [elevenlabs.io](https://elevenlabs.io) · Profile → API Keys.
Es la única que necesitas: transcribe tu audio palabra por palabra, y sin transcripción
no se pueden detectar los silencios ni los errores.

Protege el archivo: `chmod 600 .env`

## 4. Configurar lo que es tuyo

**Branding.** `references/estilo-bitacora.md` describe la identidad visual de su autor
(papel oscuro + lima). Si tienes la tuya, cambia los tokens de color y las fuentes.
Los componentes de `templates/` funcionan igual con cualquier paleta.

**Música y b-roll.** La skill asume una biblioteca local en `~/Pictures/recursos-videos/`.
Si no la tienes, pasa tus propios archivos a mano — el resto del flujo no cambia.

## 5. Empezar

```
/agente-editor-videos
```
Sin decir nada más, te muestra el menú con las 7 cosas que hace. O directo:

- *"déjalo fluido"* + el archivo → quita silencios y errores
- *"une estos clips"* → pega grabaciones por partes
- *"bájale el peso"* → comprime sin perder calidad
- *"conviértelo en curso"* → limpia una clase en vivo y la corta en lecciones

## Lo que NO incluye
- Ninguna API key (van en tu `.env`)
- La biblioteca de b-roll, música y SFX del autor
- Sus logos ni sus capturas de marca
