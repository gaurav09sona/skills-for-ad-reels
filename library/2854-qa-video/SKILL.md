---
name: qa-video
description: "Revisa técnica y visualmente un render de video (specs, sonoridad, negros, silencios, subtítulos, zonas seguras, legibilidad, sincronía voz-imagen, calidad de animación) y produce la lista de correcciones. Úsala siempre después de cada render, antes de decir que un video está listo, y cuando la persona diga que algo \"se ve mal\" o pida revisar un video."
---

# QA de video

Los tutoriales lo repiten: el modelo dirá que quedó bien sin haberlo mirado. Esta skill existe para que mires de verdad. Un video no está listo hasta que el informe técnico da `ok` y la revisión visual no tiene hallazgos abiertos.

## 0. Un solo comando (por defecto)
```
PYTHONIOENCODING=utf-8 python scripts/qa_todo.py projects/X [--video out/borrador.mp4] --brand <slug>
```
Arriba del informe va la tabla de **puertas PASS/FAIL** (`scripts/puertas.py`, `knowledge/directiva-2026-12.md`): canvas, luminancia, aire muerto, frame del gancho, CTA único, color no monocromo y subtítulos. Si alguna es FAIL el comando sale con "BLOQUEADO": corrige y repite; nunca entregues ni digas "listo" con una puerta en rojo. Después: lint del storyboard → `qa_frames.py` (técnico + hojas) → en paralelo `qa_gemini.py` (defectos visibles) y `juez_visual.py` (marca + distinción frente a los videos anteriores). Escribe `out/qa/informe.md` e imprime un resumen corto. **No abras todas las imágenes:** abre solo la hoja o el cuadro de un hallazgo que tengas que verificar, o todo si `agy` no está disponible. Cada imagen abierta y cada llamada extra relee el contexto entero.

Lo que Gemini no puede juzgar sigue siendo tuyo: sincronía voz-imagen (cuadros en tiempos exactos de `voz.json`), ritmo y que el gancho del cuadro 0 comunique.

## 1. Técnico (automático)
```
PYTHONIOENCODING=utf-8 python scripts/qa_frames.py projects/X/out/<video>.mp4 --storyboard projects/X/storyboard.json
```
Lee `out/qa/qa.json`. Esperado en final: resolución del formato (1080×1920 / 1920×1080), 30 fps, h264 yuv420p, AAC, -14 ±2 LUFS, pico < -1 dBFS, sin cuadros negros ni casi negros, sin silencios > 0,5 s dentro de la voz (puertas). En borrador la resolución es la mitad: ignora solo ese aviso.

## 2. Visual (criterios; los revisa Gemini y tú verificas hallazgos)
Revisa `knowledge/qa-checklist.md` completo; lo mínimo:
- Subtítulos: dentro de zona segura, no tapan caras ni texto de escena, palabra activa coincide con la voz, sin cortes raros de línea.
- Composición: nada importante en los 340 px inferiores ni 120 px derechos (UI de TikTok/Reels); elementos no se salen ni se solapan; personajes con suelo y sombra.
- Legibilidad: texto grande (≥ 60 px en vertical), contraste suficiente, ≤ 7 palabras en pantalla a la vez además del subtítulo.
- Ritmo: algo cambia al menos cada ~3 s; no hay "diapositivas" estáticas; la cámara se mueve suave.
- Coherencia: personaje y estilo iguales en todo el video; colores de marca correctos en CTA; handle y CTA correctos.
- **Doble criterio** (`knowledge/marca-firma.md`): ¿se reconoce la marca sin que ahogue el contenido? ¿se sostiene interés, claridad y variedad frente a los anteriores y dentro del video? El juez visual lo puntúa como `equilibrio_marca` y `variedad_interna`. Fallas recurrentes que bloquean la entrega (no son pulido): poses frontales repetidas, exteriores que parecen interiores, placas idénticas, saturación cromática.
- Gancho: el primer cuadro (0 s) ya comunica algo — muchas plataformas lo usan de portada.
Para dudas de sincronía, extrae cuadros en tiempos exactos de palabras de `voz.json`: `ffmpeg -ss <t> -i video.mp4 -frames:v 1 f.png`.

## 3. Medir contra la referencia (estilos nuevos)
`python scripts/analyze_video.py out/video.mp4 research/analisis/propios --no-transcribe` y compara `metrics.json` con la referencia (toma media, cámara %, brillo, saturación). Reporta en números.

## Informe
Escribe `out/qa/informe.md`: tabla técnico (valor/esperado/estado), hallazgos visuales con tiempo y escena, correcciones aplicadas. Corrige, vuelve a renderizar y repite hasta cerrar todo. Lo que se repita entre videos va a la bitácora del rol afectado (`knowledge/equipo/<rol>.md`) y a `knowledge/equipo/revisor-qa.md`.

## Revisión visual con Gemini (ahorra tokens)
Después de `qa_frames.py`, corre `python scripts/qa_gemini.py projects/X`. Gemini (Antigravity CLI `agy`) revisa `escenas.jpg` y la hoja de cuadros de cada popup y devuelve hallazgos en texto (`out/qa/qa_gemini.json`). Abre una imagen tú mismo solo para verificar un hallazgo o si Gemini no está disponible. Lo que Gemini no ve (sincronía con la voz, ritmo) sigue siendo tuyo.
