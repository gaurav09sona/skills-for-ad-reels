# LIVE → CURSO — convertir una clase en vivo en lecciones evergreen

Toma la grabación de una clase en vivo y entrega **el curso**: sin nada que delate el directo, cortado en lecciones que abren anunciando su paso.

`<SKILL>` = `~/.claude/skills/agente-editor-videos`.

> **El nombre del proceso**: en marketing de contenidos esto es **live-to-evergreen** (hacer *perenne* un contenido *fechado*). El paso de quitar las marcas de directo se llama *scrubbing the live markers*. No hay término canónico en español — si Dante pregunta, dile eso.

## Es un ENCADENADO, no una acción suelta

```
UNIR (si vino por partes)  →  CORTAR (fluido)  →  LIMPIAR EL VIVO  →  OPTIMIZAR  →  LECCIONES
                                  cortar.md         esta referencia    optimizar-peso.md
```

**"Dejar fluido" y "quitar el vivo" son pasos distintos.** El primero quita silencios y errores; el segundo quita contenido que tiene sentido pero delata el directo. Si Dante pide "déjalo fluido" a secas → solo `cortar.md`. Si pide "quítale lo que se vea que es en vivo" / "conviértelo en curso" / "déjame solo la parte práctica" → esto.

---

## ⛔ REGLA #1: agota la detección ANTES de renderizar

Cada pasada nueva **invalida todo el trabajo derivado**: los timestamps se recorren, hay que recortar las lecciones otra vez y las descripciones con marcas de tiempo dejan de servir.

> En una clase real se hicieron **4 renders** por no agotar la detección de entrada. Cada uno costó ~10 min de render + recortar 11 lecciones.

**Corre el detector, revisa TODO, decide TODO, y recién entonces renderiza una sola vez.**

## ⛔ REGLA #2: nunca busques delatores con una lista de palabras

Es la trampa. Buscar `"chat"`, `"minutos"`, `"la clase"` deja pasar lo que no imaginaste. En una clase real se escaparon así: **"Alumno B"** (un alumno), **"media horota"**, **"dos horitas"**, **"hasta aquí chicos"**.

Usa el script, que es **exhaustivo por construcción**:

```bash
python3 <SKILL>/scripts/detectar_vivo.py <transcripcion.json>
# ya cortaste algunos spans y no quieres volver a verlos:
python3 <SKILL>/scripts/detectar_vivo.py <t.json> --ya 0-36,669-715
```

Detecta nombres de persona por **mayúscula a mitad de frase** descartando marcas conocidas (CapCut, Canva, YouTube…). No busca nombres que conoce: encuentra los que no conoce. Más 8 familias de meta-discurso con nivel de gravedad.

Prefiere falsos positivos a falsos negativos — tú descartas leyendo el contexto, que es barato. Un falso negativo cuesta un render.

---

## Qué delata el vivo

| Familia | Ejemplos reales |
|---|---|
**Nombres propios de alumnos** ⭐ | *"lo que puso ahí Alumno A"*, *"gracias, Alumno B"*, *"dice Alumno C"* |
**El reloj de la sesión** | *"ya va media hora"*, *"son dos horitas"*, *"empecé diez minutos tarde"*, *"me llevé otra media horota"* |
**Pausas físicas** (y su regreso) | *"denme un minuto, voy por mi cargador"* → **30 s después**: *"listo, volví"* |
**Interpelación al público** | *"¿alguna duda?"*, *"pónganme una manita"*, *"ponme un uno"*, *"no me quiero ir tan rápido porque se me pierden"* |
**Lectura de chat** | *"dice aquí"*, *"nos mandó un link"*, *"me preguntan"* |
**Plataforma** | *"lo vuelves a ver en Classroom"*, *"el enlace de Zoom"* |
**Promesas de seguimiento** | *"se los posteo después"*, *"mándenme mensajito si se me pasa"* |
**Otras sesiones** | *"la clase pasada"*, *"les doy una clasecita después"* |

⭐ **Los nombres propios son el rastro más delator.** Un solo *"gracias, Alumno B"* revienta la ilusión de curso grabado.

### Lo que NO se corta

- **Preguntas del chat cuya respuesta enseña algo.** Quita el *"dice:"* y suena a duda planteada por el profesor. En la clase se conservó *"¿cuánto tiempo te tomaría un video así?"* → **40 min a 1 h**, que es información valiosa.
- **Errores que el profesor comete y corrige.** Es oro didáctico: el alumno ve cómo salir del problema.
- **Menciones genéricas al curso** (*"en las siguientes clases"*) — en un curso, "las clases" son las lecciones. Funciona.

---

## Flujo

### 1. Transcribe y detecta
```bash
python3 <SKILL>/helpers/transcribe.py <video.mp4>
python3 <SKILL>/scripts/detectar_vivo.py edit/transcripts/<video>.json
```

### 2. Decide caso por caso
Lee el contexto de cada candidato. Para cada uno: **se va entero**, **se va en parte**, o **se queda**. Arma la lista completa antes de tocar nada.

### 3. ⚠️ Localiza los cortes sobre el AUDIO REAL del archivo que vas a cortar

**No confíes en el EDL ni en los timestamps de otra versión del video.**

> `CLASE_edicion_fluida.mp4` **no cuadraba con su propio EDL**: acumulaba un desfase que llegaba a **+2 s** al final. Los cortes calculados con el EDL cayeron 2 s antes de donde debían y dejaron residuos —sobrevivió *"Creo que te quedaste con dudas"* y *"Alumno A, ¿vale?"*.

El método que funciona: extraer una ventana de ±25 s alrededor de cada corte estimado, transcribirla, y anclar el corte a la palabra exacta.

```python
# ventana por corte → transcribir → buscar la frase ancla → tiempo real
ffmpeg -ss <ini> -t 50 -i <video> -vn -ac 1 -ar 16000 win.wav
```

### 4. Revisa TODAS las costuras antes de renderizar

Un corte bien elegido puede dejar una frase partida. **De 22 costuras, 8 estaban mal** al primer intento.

Para cada corte, imprime las ~10 palabras de antes y las ~12 de después, y léelo como se va a oír:

```
▸ ventilador
   ...no control, no nada, solo la letra, ¿vale?
   => Entonces, ah, bueno, aquí ya nada más recorto la colita...
```

Errores típicos que aparecen aquí:
- **Frase partida**: el corte entra a media oración.
- **Residuo del par**: quitaste *"voy por el cargador"* pero queda *"listo, volví"* más adelante. **Búscalos siempre en pareja.**
- **Muletilla colgada**: queda un *"No,"* o un *"Eh, ok."* suelto al inicio del siguiente segmento.

### 5. Renderiza — pero mira el tamaño del EDL primero

⚠️ **`helpers/render.py` se ahoga con miles de segmentos.** Con los 2 277 rangos de la clase iba a **0.1× — unas 26 horas**.

| Situación | Qué usar |
|---|---|
Cortar **desde el original** (cientos/miles de rangos) | `render.py` solo si son pocos cientos |
Cortar **sobre un fluido ya validado** (decenas de rangos) | **ffmpeg directo** con `trim/atrim + concat` |

Cortar sobre el fluido ya aprobado es casi siempre mejor: son ~20 segmentos en vez de miles, va a **~10×**, y de paso puedes hacer corte + optimización **en una sola pasada** (CRF 23) para no perder una generación extra.

⚠️ **`render.py` reescala a 1920 de ancho.** Si la fuente es 2024×1080 o similar, te devuelve 1920×1024 sin avisar. Con ffmpeg directo conservas el tamaño original.

### 6. Verifica sobre el RESULTADO, no sobre el plan

```bash
# transcribe el video final y vuelve a pasar el detector
python3 <SKILL>/helpers/transcribe.py <final.mp4>
python3 <SKILL>/scripts/detectar_vivo.py edit/transcripts/<final>.json
```

Debe salir limpio. Además, transcribe 3-4 costuras críticas y comprueba que suenan como planeaste.

---

## Cortar las lecciones

### Dónde cortar: en la frase que anuncia el paso

**No por reloj.** Un alumno que entra directo a la lección 7 tiene que saber en cinco segundos qué va a aprender.

| ✗ Empieza así | ✓ Debe empezar así |
|---|---|
*"…okey, ya quitamos los silencios"* | **"Seguimos ahora sí a meter el stock."** |
*"…venta. Te puede-"* | **"Miren, aquí les voy a enseñar cómo hacer un truquito."** |
*"…ok."* | **"Y ya que tenemos los subtítulos, lo que hago es destacar palabras."** |

Busca cerca del punto objetivo frases que empiecen con marcadores de anuncio: *"Les voy a enseñar"*, *"Seguimos"*, *"Ahora sí pasamos a"*, *"Miren, aquí"*, *"Lo que yo hago es"*.

### Córtalas desde el fluido, no desde el video ya comprimido
Así cada lección tiene **una sola generación** de compresión, igual que el máster.

### Entrega una sola carpeta
Nada de `LECCIONES`, `LECCIONES_v2`, `LECCIONES_final`. **Una carpeta, la buena.** Borra las intermedias — si no, Dante no sabe cuál usar (le pasó y lo preguntó).

---

## Checklist de entrega

- [ ] `detectar_vivo.py` sobre el **video final** sale sin delatores
- [ ] Las costuras revisadas una por una, ninguna frase partida
- [ ] Voz íntegra: re-transcribir y comparar con `difflib` (debe dar ~100 %)
- [ ] Sync A/V < 100 ms (el padding AAC da falsos ~26 ms, es normal)
- [ ] Resolución y fps **idénticos** al original
- [ ] Cada lección abre anunciando su paso
- [ ] Una sola carpeta de salida, sin versiones viejas
- [ ] Documento con el mapa de lecciones + qué se quitó + notas para rehacerlo

## Anti-patrones

1. **Renderizar antes de agotar la detección** → 4 pasadas.
2. **Buscar delatores por lista de palabras** → se escapan los que no imaginaste.
3. **Calcular cortes desde el EDL** en vez de medirlos sobre el audio → residuos por drift.
4. **Cortar sin mirar la costura** → frases partidas.
5. **`render.py` con miles de segmentos** → 26 h en vez de 10 min.
6. **Dejar carpetas de versiones intermedias** → Dante no sabe cuál es la buena.
7. **Cortar preguntas del chat que enseñan algo** → pierdes contenido valioso por celo.
