# MOTIONS — reglas comunes a DINÁMICO, EDUCATIVO y BITÁCORA

Lo que aplica a **cualquier** montaje en Remotion. Léelo además de la referencia del estilo.

---

## ⛔ 1. Dentro de `<Sequence>`, `useCurrentFrame()` es RELATIVO

**El error más caro y el más silencioso.** Un componente dentro de una `Sequence` recibe el frame contando desde el inicio de esa Sequence, no desde el inicio de la composición.

```tsx
// ✗ ROTO — el insert nunca aparece: s va 0→2.5 pero compara contra 12.3
<Sequence from={12.3*FPS}><Insert inS={12.3} outS={16.6} /></Sequence>
const Insert = ({inS, outS}) => {
  const s = useCurrentFrame() / FPS;          // ¡0 → 4.3, no 12.3 → 16.6!
  const o = interpolate(s, [inS, inS+0.18], [0,1]);   // siempre 0
}

// ✓ BIEN — tiempos relativos dentro, absolutos fuera
<Sequence from={Math.round(12.3*FPS)} durationInFrames={...}><Insert dur={4.3} /></Sequence>
const Insert = ({dur}) => {
  const s = useCurrentFrame() / FPS;          // 0 → dur
  const o = interpolate(s, [0, 0.18], [0,1]);
}
```

**Compila perfecto y el gate de huecos pasa.** Solo se ve sacando frames del preview. Por eso el paso de revisar frames NO es opcional.

## ⛔ 2. B-roll SIEMPRE dentro de `<Sequence from={} durationInFrames={}>`
Sin ella, `OffthreadVideo` se alinea al tiempo de la composición: un clip de 6 s puesto en t=13 s sale **negro**; uno de 11 s en t=24 s sale **congelado en su último frame**. En un still parece correcto — solo se nota en movimiento. Pasó con 3 de 5 clips.

## 3. Verifica el preview con FRAMES, no con que compile
```bash
npx remotion render <Comp> /tmp/prev.mp4 --scale=0.5 --crf=30    # render completo, barato
# extrae 6-12 frames en los beats y MÍRALOS en una hoja de contactos
```
Nunca `remotion still` uno por uno: cada uno re-bundlea (~3.5 min).

## 4. El gate de huecos no ve los componentes generados en un `.map`
`auditar_huecos.py` lee props `inS/outS` del JSX. Un `INSERTS.map(...)` o un karaoke sin props **no los ve** y los reporta como huecos falsos. Decláralos:
```tsx
{/* @audit 12.30-16.60 insert videollamada */}
{/* @audit 0.16-41.20 karaoke (cubre toda la voz) */}
```
Y al revés: si el gate marca un hueco **real**, rellénalo — no lo declares para hacerlo callar.

---

## Música

### Elegir la pista con datos, no de oído
Mide cuánta energía tiene la pista **en la banda de la voz** (300–3500 Hz). Cuanto más negativo el "choque", menos compite:
```bash
TOT=$(ffmpeg -hide_banner -t 30 -i "$f" -af volumedetect -f null - 2>&1 | grep mean_volume | tail -1 | grep -oE '\-?[0-9]+\.[0-9]+')
VOC=$(ffmpeg -hide_banner -t 30 -i "$f" -af "bandpass=f=1400:width_type=h:w=3000,volumedetect" -f null - 2>&1 | grep mean_volume | tail -1 | grep -oE '\-?[0-9]+\.[0-9]+')
# choque = VOC - TOT → busca el MÁS NEGATIVO
```
Caso real: de 8 candidatas, el rango fue de −5.3 (compite) a −12.7 dB (limpia). Elige entre las mejores según el tono.

### Ducking calculado, no volumen fijo
Dante reclamó *"la música está muy alta, se pierde con mi voz"*. Un volumen fijo no basta: **calcula el ducking desde los timestamps de la voz**.
```tsx
const duck = /* 1 si hay palabra en ese frame (±0.25 s), suavizado con ventana de ~7 frames */;
const volMus = 0.085 - duck * 0.055;   // 0.085 en los respiros → 0.030 mientras habla
```
La ventana de suavizado evita que la música salte. Verifica midiendo el nivel en un tramo con voz y otro sin ella.

### Licencias
- **Contenido orgánico** → `musica/{energetica,chill,epica}` (NCS). **Crédito obligatorio** en la descripción (campo `credito` del catálogo, p. ej. `Silver Bullet - NCS`).
- **Anuncio pagado** → **SOLO** `musica/comercial/` (Mixkit). NCS en un ad es riesgo legal.
- Si no sabes cuál es, **pregunta**. Es la única pregunta obligatoria antes de elegir música.

---

## B-roll horizontal en composición vertical

Un 1280×720 en un 720×1280 pierde el **68% del ancho** al recortar. Antes de montar, **saca un frame de cada clip ya recortado y míralo**:
```bash
ffmpeg -ss 3 -i broll.mp4 -frames:v 1 \
  -vf "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280" out.jpg
```
Si el sujeto queda fuera, cambia de clip o usa panel en vez de pantalla completa. **No lo asumas.**

Y si el b-roll va a pantalla completa con texto encima, mete un degradado inferior para que el karaoke se lea:
```tsx
background: "linear-gradient(to top, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 32%)"
```

---

## Subtítulos / karaoke

**Corta los bloques en fin de frase.** Si agrupas solo por número de palabras, salen mezclas de dos frases distintas: *"grupo Solo por aquí"*, *"taller en vivo Nos"*.
```tsx
if (cur.length && (cur.length >= 4 || w.e - cur[0].t > 2.2 || w.t - prev.e > 0.45)) push();
cur.push(w);
if (/[.?!:]$/.test(w.w)) push();      // ← esta línea es la que lo arregla
```

**Oculta el tartamudeo del audio.** Si dice *"el, el enlace"*, se sigue oyendo pero no hace falta escribirlo dos veces:
```tsx
if (i > 0 && limpia(ws[i-1].w) === limpia(w.w)) return null;
```

---

## Otras reglas heredadas
- **Fuentes por CSS `@font-face` con `font-display: block`, NUNCA `delayRender`.** Un `delayRender()` sin limpiar aborta el render a los 28 s, y un `setTimeout` de rescate no dispara (Remotion controla los timers).
- **`OffthreadVideo` no acepta `loop`** → envolver en `<Loop durationInFrames={}>`.
- **Nada de partículas ni overlays girando de fondo.** Dante lo rechazó: *"innecesario"*.
- **Hooks fuera de condicionales del JSX** — hoistéalos a variables o el render crashea aunque los stills pasen.
- **Borra el archivo de salida antes del render final.** Si el render falla o se cancela, queda el viejo con nombre de "final" y se entrega por error.
