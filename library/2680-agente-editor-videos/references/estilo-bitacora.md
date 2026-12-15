# BITÁCORA — motion graphics con el branding de Dante (gancho de YouTube)

> 📌 **Lee también `references/motions-comun.md`** — reglas que aplican a TODOS los motions:
> el frame relativo dentro de `<Sequence>`, elección de música por banda vocal, ducking,
> b-roll horizontal en vertical, corte de subtítulos por frase y el gate de huecos.


Monta un **gancho/intro de YouTube** (o una sección) en Remotion con el design system de la landing de Dante: metáfora de **bitácora de laboratorio** en **modo noche**. A Dante le encantó este nivel y es el estilo que quiere para sus videos de YouTube.

`<SKILL>` = `~/.claude/skills/agente-editor-videos`. Plantilla: `<SKILL>/templates/BitacoraEdit.tsx`. Fuentes: `<SKILL>/fonts/*.woff2`.

## Fuente de verdad del diseño
Los tokens salen de `<tu-proyecto-de-marca>`:
- `app/globals.css` → bloque `.night` (los tokens ya están copiados abajo).
- `ANALISIS-DISENO-LANDING.md` → recetas de los componentes firma.
- `app/_fonts/*.woff2` → las 5 fuentes (ya copiadas a `<SKILL>/fonts/`).

Si Dante cambia la marca en la landing, **re-leer esos 3 sitios** antes de montar.
> Otro usuario: reemplaza los tokens y las fuentes por los de su propia marca.

## Tokens (modo noche, literal)
```
PAPER #16150f · PAPER2 #1c1b14 · CARD #1f1e17 · CARD2 #26251c
INK #ece9dd · INK_HI #ffffff · INK_80/60/15 = rgba(236,233,221,.80/.56/.14)
LIME #faff69 (acento único) · RED #c0392b (tachones) · SCRAWL_MUT #a0a0a0
GRID rgba(250,255,105,.05) · MARGIN_RULE rgba(250,255,105,.22)
SHADOW_PASTE 0 1px 1px rgba(0,0,0,.4), 0 10px 22px -8px rgba(0,0,0,.85)   ← "pegado al papel"
SHADOW_STAMP 2px 3px 0 rgba(0,0,0,.9)                                      ← sombra dura de botón
GLOW 0 0 18px 3px rgba(251,255,70,.4) · BIND 70px (espiral)
```

## Tipografía (rol por fuente — no mezclar)
| Fuente | Rol |
|---|---|
| **Bricolage 800** | Titulares. `line-height .86`, `letter-spacing -.04em`, 80-96px |
| **Hanken 700** | Body y subtítulos karaoke (54px) |
| **Spline Mono 600** | Etiquetas/números. 20px, `letter-spacing .12em`, UPPERCASE |
| **Caveat 700** | TODO lo manuscrito (anotaciones lima, labels de fotos) |
| Georgia *italic* | Una palabra suelta dentro del titular (contraste editorial) |

**Patrón de titular:** sans ultra-negra + **una** palabra en Caveat lima *o* en Georgia italic. Nunca las dos en la misma línea.

## Componentes firma (ya implementados en la plantilla)
- `PaperBg` — cuadrícula lima 30px + degradado radial.
- `Binding` — espiral de cuaderno (elipses cada 40px) + `margin-rule` lima. **Todo el contenido arranca en `BIND + 46`**.
- **Cámara = polaroid pegada**: fondo `CARD`, padding 12, `SHADOW_PASTE`, **rotación que alterna ±1°** en cada salto, + 2 cintas `Tape`.
- `Tape` — washi lima translúcida con rayas, rotada.
- `Stamp` — chip firma: borde 2px, fill lima, `SHADOW_STAMP`, `rotate(-.8deg)`.
- `Scrawl` — anotación manuscrita Caveat lima, rotada, con flecha opcional.
- `Insert` — b-roll a pantalla completa con etiqueta gigante. **Dos variantes:**
  - `kind` por defecto → **tachón manuscrito rojo** (SVG de 2 trazos curvos) = "esto NO se usó".
  - `kind:"lime"` → **subrayado de marcador lima + glow** = "esto SÍ es". Mismo lenguaje, sentido opuesto.
- `Panel` — b-roll lateral pegado con cinta + label manuscrito.
- `Polaroid` — foto con marco crema y label Caveat.
- `Screenshot` — captura de guía/web pegada **con scroll vertical lento** (nunca estática).
- `ToolRow` — ficha de herramienta (nº mono + logo + nombre display).
- `Karaoke` — **highlight de marcador lima** detrás de la palabra activa, texto en `PAPER`. NO texto de color.

## 🧰 KIT EXTRA — `templates/BitacoraKit.tsx`
Componentes del design system traducidos a movimiento. Cópialo a `<RMT>/src/BitacoraKit.tsx` e impórtalo. **Todos probados y compilando.**

| Componente | §  | Qué es y cuándo usarlo |
|---|---|---|
| **`Mk`** ⭐ | 5.8 | **La animación estrella del sistema.** Trazos a mano que se **dibujan** (stroke-dasharray): `oval` rodea una palabra · `underline` subraya grueso lima · `strike` tacha · `arrow` apunta. Úsalo para señalar la palabra clave de cada frase — es lo que más se siente "hecho a mano". |
| **`HeadlineFix`** ⭐ | 5.7 | El **patrón de titular estrella**: una palabra del titular se **tacha** y aparece la corrección manuscrita con ✓ (*"lo que falta es ~~talento~~ quién te pague ✓"*). Perfecto para un gancho: enuncias la creencia y la corriges en vivo. |
| **`Washi`** | 5.6 | Cinta lima rayada rotada −1.5° cruzando la pantalla, contenido en **loop infinito**. Alterna tus beneficios con lo del competidor **tachado**. Movimiento constante muy barato. |
| **`ChipOutline`** | 5.11 | Pastilla mono con **borde** (no rellena), rotación alternada ±0.8°, entrada escalonada. Para listas de features sin gritar. Contrasta con el `Stamp` lleno. |
| **`Ficha`** | 5.10 | Tarjeta con **pestaña que sobresale** ("FICHA 01"), borde ink, media 9:16 con botón play lima y badge. Para mostrar ejemplos/formatos. |
| **`StickyCTA`** | 5.15 | Barra inferior oscura que **entra desde abajo** (translateY 150%→0) con botón stamp. Para el cierre del video. |
| **`Marker`** | 5.4 | Highlight de marcador lima que **se pinta** de izquierda a derecha, para body y titulares (no solo el karaoke). |
| **`revealIn`** | 5.9 | El reveal **oficial** de la marca: sube 34px + escala 0.96→1 + **blur 6px→0**, cubic-bezier(.16,1,.3,1). El blur es la firma; un fade normal no se ve igual. |
| **`LIGHT` + `PaperLight`** | — | **Modo claro** (papel crema). Son los MISMOS componentes con otro juego de tokens. Úsalo para alternar secciones y romper la monotonía. ⚠️ sobre papel el texto lima debe ser `LIME_INK #4f5100` (dark-olive), el lima pleno no se lee. |

### Cajas, números y sellos (también en el kit)
| Componente | § | Para qué |
|---|---|---|
| **`PromptBox`** ⭐ | guías | **La caja de prompt REAL de sus guías**: carbon `#1f1f1c` + borde iron `#3a3a3a`, **Inconsolata**, prefijo **`$ ` en lima**. Con `typeS` el prompt **se escribe solo** con cursor ▋. Imprescindible en sus tutoriales, que muestran prompts todo el tiempo. |
| **`Code`** | guías | Código inline, fondo graphite `#282828` + Inconsolata. Para nombres de campos/herramientas. |
| **`Callout`** | guías | La caja de aviso **"⚠ ANTES DE EMPEZAR"**: fondo lima al 7%, borde lima, etiqueta mono arriba. |
| **`Checklist`** | 6.12 | Lista con **cuadraditos lima que se marcan uno por uno**. Para "lo que necesitas" / "lo que incluye". |
| **`BigNumber`** | 6.5 | **Cifra gigante en lima** con glow + anotación Caveat al margen + sub. Para datos ("10s", "$0/mes"). |
| **`StampWord`** | 6.3 | Palabra **enmarcada** en caja rotada, dentro de un párrafo. ⚠️ reserva su espacio: haz que aparezca **casi junto** con el párrafo, si no se ven huecos en la frase. |
| **`Seal`** | 6.13 | Sello circular con glow ("SIN CÁMARA / 0 / editores"). Para garantías o remates. |

**Tema TERMINAL vs BITÁCORA:** los prompts y el código vienen del otro proyecto de Dante (`lead_magnets_dante`, las guías de la Bóveda) — tema *"phosphor terminal at midnight"*. **Conviven sin problema** porque comparten el lima `#faff69`; los tokens están en `T` dentro del kit y la fuente es `fonts/inconsolata.woff2`.

**Del sistema NO sirven para video** (son interacción): FAQ acordeón, scroll-snap de los carruseles, estados `:hover`.

### ⚠️ Sobre el modo claro — decisión explícita de Dante (§8 del análisis)
> *"se conserva la paleta ORIGINAL (papel beige + modo noche), **alternando secciones**; lo ÚNICO que cambia es el acento lima → `#faff69`. NO se oscurece toda la página."*

Su landing es **mayoritariamente papel crema** con bloques oscuros al centro (números, comparador, manifiesto, precios). Para **video** elegimos modo noche completo — decisión consciente y aprobada por él, porque su cámara es oscura y el papel claro chocaba. Pero si en un futuro pide "más como la landing", la respuesta es **alternar**: papel para explicar, noche para punches y cifras. Está listo con `LIGHT` + `PaperLight`.

## Flujo
1. **Insumos**: video ya fluido (pásalo antes por `cortar.md`) + qué es el gancho. Si son 2 piezas (cold open + cámara), únelas primero con `unir.md`.
2. **Analizar**: transcribe y saca los **timestamps word-level de las palabras clave** → los chips/insertos caen EN la palabra. `captions_<slug>.json` = `{fps, words:[{t,e,w}]}` desde el segundo en que empieza la voz.
3. **Plan + CHECKLIST DE ASSETS (gate)**: beat por beat + qué genero yo vs qué sube Dante. Busca b-roll con la skill `recursos-para-guion` (revisa su biblioteca ANTES de bajar).
4. **Construir**: copia `BitacoraEdit.tsx` → `<RMT>/src/<Slug>.tsx`; set `CLIP`, `BEATS_CAM`, `INSERTS`, `PANELS`; regístrala en `Root.tsx`.
5. **Preview**: `--scale=0.5 --crf=30` (render completo) y extrae frames con ffmpeg. **NO hagas stills uno por uno**: cada `remotion still` re-bundlea (~3.5 min); un render a media escala sale más barato y te deja sacar todos los frames que quieras.
5.5. **⭐ AUDITAR HUECOS (gate obligatorio)**: `python3 <SKILL>/scripts/auditar_huecos.py <RMT>/src/<Slug>.tsx` → debe dar **0 huecos** (ver la regla #1). Rellena y repite hasta que pase.
6. **Render final**: `--crf=18`. **Borra el archivo de salida anterior antes de lanzar** — si el render falla o lo cancelas, te queda un archivo viejo con el nombre "final" y se lo entregas a Dante por error (casi pasó). Verifica el **timestamp** del archivo antes de entregar. Comprueba duración, silencios y que los SFX suenen (compara niveles contra el video base), y **re-transcribe el render** para confirmar que la voz quedó íntegra.

## 🚫 REGLA #1 DE DANTE: **0 ESPACIOS VACÍOS**
> *"no debe haber espacios vacíos, todo es dinámico"*

Ningún momento del video puede quedarse con **solo la cámara y nada más** — salvo el cold open. Dante lo reclama en cuanto pasa (lo detectó en un tramo de 4.4s).

**Verifícalo con el script, NUNCA a ojo:**
```bash
python3 <SKILL>/scripts/auditar_huecos.py <RMT>/src/<Slug>.tsx
```
Sale con código 1 y lista los tramos > 0.6s sin overlay. **Debe dar `✅ 0 huecos` antes de cada render final.**
- Los tramos < 0.6s son **transiciones normales** (el cruce entre un elemento que sale y el siguiente que entra), no huecos.
- El hueco que arranca en 0 es el **cold open** y va limpio a propósito.
- Un overlay escrito **inline** (un `AbsoluteFill` con IIFE, sin props `inS/outS`) el script no lo ve → decláralo con un comentario `@audit`, en `//` o en `{/* */}`:
  ```tsx
  {/* @audit 34.61-38.6 WarnFrame */}
  ```

**Cómo rellenar un hueco** (en este orden de preferencia):
1. **Muestra el resultado real como prueba.** Si tu voz afirma algo del resultado ("la modelo habla en español con gestos naturales"), pon **el propio anuncio hablando** en un panel — no b-roll genérico. Es la prueba visual de lo que dices y es lo que más convence.
2. **Stamps sincronizados a la palabra exacta** (saca los timestamps word-level).
3. **Panel de b-roll** al lado libre.
4. **Captura con scroll** si hay algo que mostrar (guía, web, app).
5. Si el hueco es < 1.5s: **extiende el elemento anterior** o **adelanta el siguiente**. No metas un elemento nuevo por 1 segundo.

## Mostrar capturas (guías, webs, apps) — `Screenshot`
Tres parámetros que hay que calibrar SIEMPRE, e iterar mirando el frame:
- **`zoom`** (% del ancho del marco que ocupa la imagen): al **100% el texto es ilegible**; al **170% se corta el título**. El punto dulce suele ser **120-130%**.
- **alineación IZQUIERDA** (`left: 0`, no centrada): en una web el título vive a la izquierda; si centras, lo decapitas.
- **`scroll`** ≈ **0.15-0.20**. Más que eso llega a las zonas en blanco de la página y se ve vacío. El movimiento es para dar vida, no para recorrerla toda.

Y va **pegada con cinta** como todo lo demás. Nunca una captura plana y estática.

## Clips verticales en panel
`Panel` acepta `ratio` (alto/ancho): **0.6** horizontal · **1.35** para un clip 9:16. Si metes un vertical en un marco horizontal, lo recortas casi todo.

## ⛔ Errores reales — no repetirlos
1. **B-roll SIEMPRE dentro de `<Sequence from={} durationInFrames={}>`.** Sin Sequence, `OffthreadVideo` se alinea al tiempo de la composición: un clip de 6s puesto en t=13s sale **negro**, y uno de 11s en t=24s sale **congelado en su último frame**. En un still parece correcto — solo se nota en movimiento. Pasó con 3 de 5 clips.
2. **Fuentes por CSS `@font-face`, NUNCA `delayRender`.** Durante el render los timers están controlados: un `delayRender()` que no se limpia aborta todo ("was called but not cleared after 28000ms") y un `setTimeout` de rescate **no se dispara**. Usa `font-display: block` + `<style>{FONT_CSS}</style>`.
3. **`OffthreadVideo` no acepta `loop`** → envolver en `<Loop durationInFrames={}>`.
4. **Música MUY por debajo de la voz**: `0.085` donde no hay voz → **`0.045`** mientras habla. Dante lo reclamó: *"la música está muy alta, se pierde con mi voz"*.
5. **NADA de partículas ni overlays girando en el fondo.** Dante lo rechazó: *"innecesario"*. El light leak puntual en los punches sí.
6. **Cold open limpio**: si abre con un resultado/anuncio, los primeros ~9s van **sin un solo texto encima**, solo un zoom imperceptible (1.0→1.035). Es lo que sostiene la ilusión.
7. **Verifica el ancho real de la imagen antes de elegir el ratio del marco** (una foto 9:16 en un marco 1:1.3 se recorta la mitad).
8. Los paneles laterales van al **lado libre** según dónde esté la cámara en ese beat — no en una posición fija.
9. **Etiquetas tipo "ENTRADA 01"**: son guía de trabajo de Dante, **NO van en el video**.

## Duración y ritmo
Un gancho real son **15-25s**. Si la pieza es más larga (una intro de 60s), concentra la artillería en los primeros **~25s** y de ahí en adelante aligera: cámara más estable y refuerzos puntuales. Reframes cada 2-4s en la zona densa.

---

> ℹ️ **Nota:** esta referencia menciona otras skills del autor (`recursos-para-guion`,
> `empaquetado-youtube`, `descripcion-skool`) que **no vienen en este paquete**. Donde aparezcan,
> haz ese paso a mano o con tus propias herramientas: el resto del flujo funciona igual.
