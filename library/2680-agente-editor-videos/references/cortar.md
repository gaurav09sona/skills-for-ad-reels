# CORTAR — dejar fluido un video (silencios + errores)

Quita silencios, arranques en falso y repeticiones **sin tocar la voz** y con audio sincronizado.

`H = <SKILL>/helpers`. `transcribe.py` necesita `ELEVENLABS_API_KEY` (env o `.env`).

## Motor real
```
transcribe.py  →  cut_silences.py  →  render.py (o ffmpeg directo, ver abajo)
```
> Versiones anteriores de esta referencia mencionaban `build_edl.py` y `cut_scan.py`. **No existen.**
> El motor es `cut_silences.py`. Si algún día se escriben, actualiza esto.

---

## ⭐ LOS PARÁMETROS DEPENDEN DEL TIPO DE CONTENIDO

**No hay un default único.** Dante reclamó un corte demasiado apretado: *"se nota como que no alcanza a decir las palabras completas cuando ya está diciendo la otra"*.

| Contenido | collapse / pad | Por qué |
|---|---|---|
**Pantalla compartida, tutorial, demo** | `0.12 / 0.04` | Hay mucho aire muerto mientras opera; apretar ayuda |
**Clase hablada, live largo** | `0.16 / 0.08` | Respeta la respiración del orador |
**Anuncio, voz IA, talking head corto** | `0.25 / 0.10` | Ya viene sin muletillas; apretar lo vuelve atropellado |

### ⚠️ El `pad` recorta la COLA de cada palabra
Con `pad 0.04` las palabras salen **~12 ms más cortas** de media. Eso es exactamente lo que se oye como "no termina de decirla". Con `pad 0.10` se recupera.

**Compruébalo con datos, no de oído:**
```python
# duración media de palabra: original vs fluido — si baja >8 ms, el pad está comiendo
st.mean(float(x["end"])-float(x["start"]) for x in W)
```
Caso real: original 237 ms → tight 225 ms (✗) → suelto 235 ms (✓).

---

## Repeticiones: RETÓRICA vs TARTAMUDEO

**Dante repite para enfatizar. Es su estilo, no un error.** En una clase suya salieron **165 repeticiones** y solo 40 eran tropiezos.

**Clasifica por el hueco entre una y otra:**

| Hueco | Qué es | Acción |
|---|---|---|
**< 0.12 s** | Tartamudeo | **Quitar** — deja solo la última ocurrencia |
0.12 – 0.30 s | Dudoso | Preguntar a Dante |
**> 0.30 s** | Énfasis deliberado | **NO tocar** |

```
✗ quitar:   "aquí está, [40ms] aquí está, aquí está"   ·   "Listo, [70ms] listo, listo, listo"
✓ dejar:    "No te desesperes. [700ms] No te desesperes."   ·   "Solamente dos. [820ms] Solamente dos."
```

La pausa antes de repetir **es** el énfasis. Quitarla le cambia la forma de hablar. **Pregúntale** antes de cortar en bloque; si son muchas, muéstrale los tres grupos con ejemplos y que elija.

### Otros patrones de error (revisar SIEMPRE con contexto)
- **Token cortado**: Scribe marca `Esa--`, `demo--`. El span debe cubrir el **primer intento completo**, no solo el token.
- **Frase reiniciada**: *"probemos con otro, probemos con otro ángulo"* — la misma secuencia reaparece a ≤1.2 s.
- **Autocorrección con "perdón" DESPUÉS**: *"grábalo… guárdalo, perdón"* → **dos cortes**, el intento malo y el "perdón".

### Modismos mexicanos protegidos — NUNCA son tartamudeo
`luego luego` (= de inmediato) · `casi casi` · `apenas apenas` · `ahí ahí` · `muy muy` · `nomás`

---

## ⛔ RENDER: mira cuántos segmentos tiene el EDL ANTES de lanzar

**`render.py` y el filtergraph de ffmpeg escalan PÉSIMO con el número de segmentos.** No es lineal:

| Segmentos en un filtergraph | Velocidad |
|---|---|
100 | **13.7×** |
350 | **0.9×** |
2 277 | **0.1×** ← 26 horas |

Un EDL de 2 h de clase trae **2 500–4 200 segmentos**. Lanzarlo de una sola vez tarda **un día**.

### Regla
| Segmentos | Cómo renderizar |
|---|---|
**≤ 150** | `render.py` directo, o ffmpeg con un solo filtergraph |
**> 150** | **POR BLOQUES de 100** (abajo) |

### Render por bloques (probado: 26 h → 20 min)
1. Parte los rangos en bloques de **100**.
2. Un `filter_complex_script` por bloque → un `.mp4` por bloque, **todos con los mismos parámetros**.
3. Concatena los bloques con `concat demuxer -c copy` (cada bloque empieza en keyframe → unión limpia).
4. **`loudnorm` al final, en una sola pasada** sobre el concatenado (`-c:v copy -af loudnorm`). Nunca por bloque: cada trozo quedaría a distinto nivel.

```bash
ffmpeg -v error -y -i "$SRC" -filter_complex_script "$f" -map "[vo]" -map "[ao]" \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 "$OUT"
```

⚠️ **El script de bloques debe verificar que la fuente siga existiendo en cada iteración.** Pasó: Dante movió el archivo a mitad del proceso, los últimos 3 bloques fallaron, y el script concatenó los 25 que tenía → entregó un video **incompleto sin avisar**. Aborta si falta la fuente, no sigas.

---

## ⚠️ Dos trampas de `render.py`

**1. Reescala a 1920 de ancho.** Una fuente 2024×1080 vuelve como **1920×1024** sin avisar. Si la resolución no es estándar, usa **ffmpeg directo**.

**2. Revienta con audio suelto** (mp3/wav): intenta mapear `0:v:0` y sale con error 234. Para audio sin video, ffmpeg directo:
```bash
# atrim/concat + loudnorm DENTRO del filtergraph (no se puede -af con filter_complex)
[0:a]atrim=start=..:end=..,asetpts=PTS-STARTPTS[a0]; ... concat=n=N:v=0:a=1,loudnorm=I=-14:TP=-1:LRA=11[ao]
```

---

## Flujo
1. **Transcribir**: `python3 H/transcribe.py "<video>"` → `edit/transcripts/<video>.json`
2. **Analizar**: silencios, repeticiones (clasificadas por hueco), arranques en falso.
3. **Mostrar los spans a Dante** antes de cortar (regla #4 del agente). Para las repeticiones dudosas, que elija.
4. **EDL**: `python3 H/cut_silences.py "<video>" --collapse X --pad Y [--exclude A-B ...] -o edit/edl.json`
5. **Renderizar** según el número de segmentos (tabla de arriba).
6. **Verificar** (obligatorio, ver abajo).
7. Entregar + resumen: cuánto se quitó, qué errores y qué se respetó.

## Verificación — SIEMPRE, sobre el resultado
```python
# 1. voz íntegra: re-transcribir y comparar con difflib (debe dar ~100%)
sm = difflib.SequenceMatcher(None, A, B); sm.ratio()
# 2. duración media de palabra: no debe bajar >8 ms (si baja, el pad come colas)
# 3. resolución y fps idénticos al original
# 4. arranque y cierre sin colgados
```
Si el verificador marca una palabra perdida, **ve al EDL y compruébalo** antes de dar por hecho que se cortó: suele ser la transcripción escribiendo "55" en una pasada y "cinco cinco" en otra. Pasó tres veces.

## Notas
- **Pumping / atropellado** = cortes demasiado densos → sube el `collapse`, NUNCA denoise.
- Re-cortar siempre desde el **ORIGINAL**, no encadenar sobre un fluido ya renderizado.
- Un `--exclude` puede quedar **reintroducido por el pad**: con `pad 0.10`, un corte que termina 20 ms antes de una palabra la vuelve a capturar. Si tras cortar sigue apareciendo lo que quitaste, **ajusta el rango del EDL a mano**.
