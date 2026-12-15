# BITÁCORA VERTICAL — reel 9:16 con el branding de Dante

> 📌 **Lee también `references/motions-comun.md`** — reglas que aplican a TODOS los motions:
> el frame relativo dentro de `<Sequence>`, elección de música por banda vocal, ducking,
> b-roll horizontal en vertical, corte de subtítulos por frase y el gate de huecos.


Variante del formato **Bitácora** (ver `estilo-bitacora.md`) para **reels/TikTok/Shorts**
verticales. **MISMO** design system (papel noche + lima, espiral, cámara-polaroid, tachones,
karaoke con marcador, stamps, scrawls) — cambia el **lienzo (9:16)** y el **layout** para que
todo quede legible en celular y fuera de la UI de la app.

`<SKILL>` = `~/.claude/skills/agente-editor-videos`.
Plantilla: `<SKILL>/templates/BitacoraVertical.tsx`. Fuentes y kit: los mismos.

## Lo que NO cambia (respecto a la horizontal)
- Tokens `.night`, las 5 fuentes y sus roles, y TODOS los componentes/kit (Stamp, Scrawl,
  Insert, Panel, Polaroid, Screenshot, ToolRow, Punch, Karaoke, Mk, HeadlineFix, etc.).
- Las **reglas duras**: 0 huecos (`auditar_huecos.py`), b-roll dentro de `<Sequence>`,
  fuentes por `@font-face`, música 0.085→0.045, cold open limpio, capturas con scroll.
- El flujo (cortar → transcribir word-level → plan+checklist → construir → auditar → render).

## Lo que SÍ cambia (adaptación vertical)

### 1. Lienzo
`W = 1080, H = 1920` (9:16). Registrar la composición con esas dimensiones.

### 2. Zonas seguras (la app tapa los bordes) — REGLA NUEVA
La UI de IG/TikTok tapa arriba y abajo. **Nada importante fuera de la zona segura:**
- **Arriba:** primeros **~220px** (usuario, sonido) → libre de texto clave.
- **Abajo:** últimos **~480px** (caption, botones, CTA de la app) → libre de texto clave.
- **Zona segura de contenido:** `y ≈ 230 … 1440`. Karaoke y titulares viven ahí.
- Constante en la plantilla: `SAFE_TOP = 230`, `SAFE_BOT = 480` (→ `y` útil hasta `H - SAFE_BOT`).

### 3. Layout de la cámara (vertical)
En vertical la cámara **no salta de izquierda a derecha** (no cabe); alterna entre:
- `FULL` — pantalla completa (cold open, punches, remates). La cámara manda.
- `CAM_TOP` — cámara encogida a **polaroid en la mitad superior** (deja la mitad de abajo
  para b-roll/paneles/scrawls). Es el equivalente vertical del "beat" horizontal.
- `CAM_MID` — polaroid centrada un poco más chica, para cuando el foco es un overlay grande.
Rota ±1° al saltar (igual que la horizontal). Los paneles/insertos caen en la **mitad libre**
(normalmente abajo, cuando la cámara está en `CAM_TOP`).

### 4. Karaoke — MÁS protagonista (los reels se ven sin sonido)
- Posición: centrado, en la **zona segura baja** (`bottom ≈ 520`, es decir ~y1400), NO pegado
  al borde inferior (ahí están los botones de la app).
- Tamaño: **58-64px** (más grande que en YouTube).
- **Máx 3-4 palabras por línea** (el ancho es 1080, no 1920) → en la plantilla, agrupar por
  `cur.length >= 4 || span > 1.8`.
- Mismo highlight de marcador lima detrás de la palabra activa.

### 5. Tamaños (ajuste por ancho 1080)
- Titular (`Headline`/`Punch`): **64-80px**, `width ≈ 900`, centrado o desde `BIND+40`.
- `Insert` (b-roll full): label **~130px** (cabe en 1080 sin cortarse).
- Stamps/Scrawls: iguales, pero reposicionados a la zona segura y sin encimar el karaoke.
- Paneles: `w ≈ 520-720`, centrados o al lado libre de la cámara.

### 6. Ritmo
Reel = **20-40s**. Más rápido que YouTube: reframes/beats cada **1.5-3s**, karaoke siempre
presente, y **cierre con CTA** (`StickyCTA` del kit + la keyword grande "comenta PIEL 👇" en
zona segura).

## Estructura recomendada del reel (encaja con el guión de reel)
1. **Gancho (0-3s)** — `FULL`, resultado/wow, cold open limpio o con un solo titular.
2. **Problema (3-9s)** — cámara a `CAM_TOP` + scrawl/stamp del dolor.
3. **Demo (9-20s)** — b-roll de resultados a pantalla (`Insert`) + paneles.
4. **Tease del método (20-28s)** — stamps/`ToolRow` (las herramientas) + capturas de la guía.
5. **CTA (28-38s)** — `StickyCTA` + keyword gigante "comenta [PALABRA] 👇". UNA sola CTA.

## Al aplicarla a un video
1. Copia `templates/BitacoraVertical.tsx` → `<RMT>/src/<Slug>V.tsx`.
2. `CLIP`, `FPS`, `DUR`; transcribe word-level → `captions_<slug>.json`.
3. Rellena `BEATS_CAM` (FULL/CAM_TOP/CAM_MID), `INSERTS`, `PANELS`.
4. Regístrala en `Root.tsx` con `width={1080} height={1920}`.
5. `auditar_huecos.py` → 0 huecos. Render `--crf=18`.

## ⭐ ESTILO CONFIRMADO POR DANTE (reel_piel) — aplícalo por DEFECTO

Decisiones que Dante aprobó armando su primer reel. **Son la regla, no opcionales.**
Referencia viva: `<RMT>/src/ReelPielV.tsx`.

1. **El B-ROLL VISUAL es el protagonista, NO Dante.** El video-guía/resultados va a **pantalla
   completa** casi todo el reel. Dante NO manda la pantalla.
2. **Dante va en un CÍRCULO pequeño arriba** (centro, ~340px, borde lima). Y **NO aparece
   siempre**: sale solo en algunos segmentos (hook-problema, método, endcard) y **desaparece en
   la demo pura de b-roll y en la CTA**. Alternar da dinamismo.
3. **La VOZ es independiente del círculo:** va en su propio `<Audio src={CLIP}>` a duración
   completa. El `OffthreadVideo` del círculo va **`muted`**. Así la voz **siempre** se escucha
   aunque el círculo no esté (si la voz depende del círculo, se corta → error real).
4. **TÍTULO GANCHO en los primeros ~3s** (frena el scroll): grande, **centrado**, provocador /
   callout (ej. "DEJA DE HACER PIEL DE PLÁSTICO"), con **una palabra en marcador lima que se
   pinta** (stroke-dasharray/scaleX). Entrada con golpe (scale + shake). **Durante el título el
   círculo NO aparece.** Ese título reemplaza cualquier otro gráfico en esos 3s.
5. **ZONAS separadas para que NADA se encime** (reclamo explícito): círculo ARRIBA (y~260-600) ·
   gráficos al CENTRO (y~700-1180, uno por beat) · karaoke ABAJO fijo (y~1420). Nunca meter dos
   textos grandes en la misma zona/tiempo.
6. **CTA:** si la **guía ya se ve en el fondo** (b-roll de la guía a pantalla), **NO** repetir un
   panel/captura de la guía encima. El fondo basta. El endcard = **"comenta [KEYWORD]"** gigante
   (la keyword la dice Dante en su voz; debe coincidir con su Manychat). UNA sola CTA.
7. **Fluidez:** b-roll a pantalla en `<Sequence>` con **fade-in de ~6 frames** (crossfade con el
   clip anterior; arrancar cada Sequence ~5 frames antes). Cortes de b-roll en la palabra clave.
8. **Recorte del b-roll ajeno:** si Dante filma resultados desde su pantalla, recórtalos tight
   (`crop=940:1560:70:120,scale=1080:1920`) para quitar pestañas/borde/reflejo.

### 🎙️ VOZ TIPO ESTUDIO (lo aprendido a la mala)
  ruido. Además **prepende un jingle de ~6.4s** que el helper recorta (verificar sync después).
- **Para un "estudio" AUDIBLE en su voz**, aplicar una **cadena broadcast con ffmpeg** (da
  carácter, no solo corrige), preservando el sync:
  ```
  highpass=f=80, equalizer=f=95:g=2.5 (calidez), equalizer=f=340:g=-3 (quita mud),
  equalizer=f=3600:g=4.5 (presencia), equalizer=f=7200:g=-2.5 (de-ess),
  equalizer=f=11500:g=2.5 (aire), acompressor=threshold=-21dB:ratio=3.5:makeup=3,
  loudnorm=I=-14:TP=-1.3:LRA=6, alimiter=limit=0.97
  ```
- **Verificar** que el render tomó la voz nueva: comparar loudness/agudos en una zona de voz
  (render ≈ voz procesada, ≠ original).

## 🎯 CUANDO DANTE PASA 2 VIDEOS: voz + visuales — cómo sincronizar

Dante suele entregar **DOS** archivos (así se ahorra explicar los beats):
- **Video HABLADO** (él a cámara, su voz) → es la **columna**: manda el audio y el karaoke.
- **Video de VISUALES / "guía"** → él **graba/muestra QUÉ debe verse en cada parte** (resultados,
  capturas, ejemplos), normalmente **en el orden de su narración**. Es el "qué mostrar", no el
  audio.

**El video de visuales dice QUÉ mostrar; la voz (su transcripción) dice CUÁNDO. Se casan por
CONTENIDO, no por tiempos inventados.** Flujo:

1. **Transcribe el video HABLADO** word-level → sus palabras + timestamps exactos (`transcribe.py`).
   Ese timing manda todo (beats, karaoke, dónde cae cada visual).
2. **Analiza el video de VISUALES**: extrae frames (ffmpeg) y **míralos** (Read) para identificar
   cada visual; si narra, transcríbelo también. Deduce a qué **frase/palabra** de la voz
   corresponde cada visual (ej. "poros reales" → macro de piel; "Google Flow" → su logo; "la guía"
   → el video de la guía). Si el video de visuales sigue el mismo guión, su orden ≈ el de la voz →
   mapea casi 1:1.
3. **Recorta/limpia los visuales**: si los filmó desde su pantalla, quítales pestañas/borde/reflejo
   (`crop=940:1560:70:120,scale=1080:1920`) y córtalos en segmentos por escena.
4. **Coloca cada visual en el timestamp EXACTO** de la palabra/frase de la voz (b-roll a pantalla),
   usando los tiempos de la transcripción — nunca a ojo.
5. **Monta con el estilo Bitácora Vertical** (arriba): b-roll protagonista, Dante en círculo por
   segmentos, título gancho 3s, karaoke, endcard con keyword.
6. **La VOZ** sale del video hablado (`<Audio src={CLIP}>` continuo, + cadena broadcast si pide
   estudio). El video de VISUALES va **`muted`** (solo imagen).
7. `auditar_huecos.py` → 0 huecos. Render `--crf=18`. Verifica sync (que los visuales caigan en la
   palabra correcta) y que la voz esté íntegra.

Ejemplo hecho: `reel_piel_fluido.mp4` (voz) + `A1E881E9…mp4` (montaje de pieles que Dante filmó de
su pantalla) → los cortes de piel cayeron en "poros/vello/brillo/líneas", sincronizados a su voz.

## 🎯 REEL DE UNA GUÍA DE LA BÓVEDA — DOS FASES (⭐ confirmado por Dante)

Cuando Dante pida un **reel de una guía** (ej. "hazme el reel de la guía Editorial"), es SIEMPRE en
**dos fases separadas** — NO brincar directo a editar:

### FASE 1 — GUIÓN PRIMERO (antes de tocar el editor)
1. **Lee la guía** (su cuerpo, sus imágenes reales, su keyword, su ejemplo). El reel va **ACORDE A
   LA GUÍA**: mismo ejemplo (antes/después reales), misma keyword del CTA, y describe lo que la guía
   REALMENTE hace (ej. si dice "casi sin color / monocromático", NO digas "blanco y negro").
2. Escribe el **guión de ~30s a cámara**: **gancho controversial de 3s** (elige 1, ofrece 2-3),
   cuerpo que **demuestra el ejemplo de la guía** (narrado como demo: "subes una foto —esta— y la
   referencia… y te devuelve esto"), y **CTA = comenta [KEYWORD de la guía]**. Entrégalo como
   teleprompter + un **mapa "lo que dices ↔ lo que se muestra"**.
3. Dante lo **revisa/ajusta**, graba a cámara y te pasa **su video hablando** (`<keyword>_fluido.mp4`).
   **No edites hasta tenerlo.**

### FASE 2 — EDICIÓN SINCRONIZADA PALABRA POR PALABRA
1. **Transcribe word-level** (`helpers/transcribe.py`, ElevenLabs Scribe) → `captions_<slug>.json`
   con `{t,e,w}`. Ese timing manda TODO.
2. **Saca los timestamps exactos** de las frases-ancla (ej. "Subes" 3.66s, "referencia" 6.2s,
   "resultado" 10.9s, "Comenta [keyword]" 20.9s) y **cada corte de b-roll cae EXACTO en esa
   palabra** — nunca a ojo.
3. **Antes → después DESDE EL SEGUNDO 0.** Abre con un **split ANTES | DESPUÉS** (las imágenes
   REALES de la guía: el antes que Dante subió + el resultado), con etiquetas y flecha lima. Es lo
   que hace que "se entienda". Reforzar el después en su beat.
4. **Etiquetas por paso** (1·TU FOTO → 2·LA REFERENCIA → 3·PEGA EL PROMPT → DESPUÉS ✨ → montaje).
5. **Cortes DUROS** entre láminas (nada de crossfade: encima dos posters con texto y **garabatea**
   el apellido — se vio "BLVAERA"). Punch-in (scale) por corte para dinamismo.
6. **Láminas 4:5 → `contain` (por alto), nunca `cover`** (cover recorta el apellido). Círculo de
   Dante en la **ESQUINA** (centrado tapa la cara del poster/resultado). Karaoke **arriba de la UI
   de IG**. Endcard = **chip con la keyword de la guía**.
7. Voz continua (`<Audio>` + cadena broadcast estudio), música suave que no tape. Render `--crf=19`,
   verifica sync frame a frame.

**Falla a evitar (pasó y Dante lo rechazó):** editar sin guión aprobado, no mostrar el antes/después
real desde el inicio, y cortar el b-roll "a ojo" en vez de a la palabra exacta. Ejemplo bien hecho:
`reel-editorial-hablado.mp4` (guía Editorial, keyword EDITORIAL55) → `remotion-motions/src/ReelEditorialTalk.tsx`.
