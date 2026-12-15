# Instalación guiada

**No tienes que entender nada de esto.** Abre Claude Code, pega el bloque de abajo y él se encarga.

---

## Cómo abrir Claude Code

1. Abre la app **Terminal** (en Mac: `Cmd + Espacio`, escribe "Terminal", Enter)
2. Escribe `claude` y pulsa Enter
3. Cuando aparezca el cursor, **pega el prompt completo** de abajo y Enter

---

## El prompt — cópialo entero

```
Quiero instalar la skill "agente editor de videos" en mi Claude Code. Guíame paso a paso,
tú haz el trabajo y explícame en lenguaje sencillo — no soy programador.

REPOSITORIO: https://github.com/dantedelao89/skill-editor-videos

Haz esto en orden y no avances de un paso al siguiente hasta confirmar que funcionó:

PASO 1 — Revisa qué tengo instalado
Comprueba si tengo ffmpeg, python3 y las librerías requests, numpy y soundfile.
Dime en una tabla qué tengo y qué me falta, sin tecnicismos.

PASO 2 — Instala lo que falte
Si falta ffmpeg, instálalo (en Mac con Homebrew; si no tengo Homebrew, instálalo primero
y avísame que puede tardar unos minutos). Si faltan las librerías de Python, instálalas.
Pídeme permiso antes de instalar algo y dime para qué sirve cada cosa.

PASO 3 — Descarga la skill
Clónala con este comando exacto (la carpeta destino debe llamarse agente-editor-videos):
git clone https://github.com/dantedelao89/skill-editor-videos.git ~/.claude/skills/agente-editor-videos
Confirma que la carpeta quedó creada y que dentro está el archivo SKILL.md.

PASO 4 — Mi API key de ElevenLabs
La skill transcribe el audio para saber dónde cortar, y eso necesita una cuenta de ElevenLabs.
Explícame en 3 líneas cómo crear la cuenta y sacar la key (elevenlabs.io → perfil → API Keys),
y espera a que te diga que ya la tengo.
Cuando te la dé, créame el archivo .env en la carpeta donde voy a tener mis videos,
ponle permisos seguros, y confirma que la key funciona haciendo una prueba real contra la API.
Si la prueba falla, dime exactamente qué salió mal y cómo arreglarlo.

PASO 5 — Prueba que todo sirve
Pregúntame si tengo un video a mano para probar. Si te digo que sí, pídeme la ruta,
déjalo fluido y muéstrame el resultado: cuánto duraba antes, cuánto dura ahora
y qué le quitaste. Si no tengo ninguno, dime cómo probarlo después.

PASO 6 — Enséñame a usarla
Termina con una lista corta de las frases que puedo escribirte para editar mis videos,
sobre todo las de quitar silencios y errores. Y dime qué hacer si un corte me queda
demasiado apretado.

Importante: si algo falla en cualquier paso, párate ahí, explícame qué pasó
en lenguaje normal y arréglalo antes de seguir.
```

---

## Después de instalar

Para usar la skill, abre Claude Code **en la carpeta donde tengas tus videos** y escribe cosas como:

```
déjalo fluido mi_video.mp4
quítale los silencios y los errores
une estos clips
bájale el peso
```

Si un corte te queda muy apretado, díselo tal cual: *"quedó muy cortado, déjalo más suelto"*.

## Para actualizar más adelante

Cuando haya mejoras, pega esto en Claude Code:

```
Actualiza la skill del editor de videos:
cd ~/.claude/skills/agente-editor-videos && git pull
Después dime qué cambió.
```
