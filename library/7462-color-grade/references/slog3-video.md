# S-Log3 / video LOG (Sony) — guía

Guía para colorear video **Sony S-Log3** por código (probado en a6700; aplica a otras Sony S-Log3).

## Por qué NO usar `grade_video.py` para log
`grade_video.py` asume video display (sRGB/Rec.709) y hace `srgb_decode`. El S-Log3 es **log/plano** → linealizarlo como sRGB lo deja lavado. Usa **`grade_video_slog3.py`**, que invierte la curva S-Log3 (`slog3_decode`) antes del look. Mismo motor `grade()` → look consistente con las fotos.

## Pipeline correcto
```
S-Log3 (MP4) → ffmpeg decode (bt709, in_range=full, 16-bit) → invertir curva S-Log3 → grade() → encode
```
- **Decode**: forzar `scale=...:in_range=full:in_color_matrix=bt709` (Sony graba full-range; el container suele venir con color_space=unknown). El script decodifica a **`rgb48le` (16-bit)** para preservar el 10-bit del source (con 8-bit también funciona, sin pérdida).
- **Gamut / matriz** (decisión EMPÍRICA, no por el tag):
  - Lee el sidecar `.XML` (`CameraUnitMetadataSet`): `CaptureGammaEquation` (s-log3) y `CaptureColorPrimaries`.
  - **Regla práctica:** genera un frame **neutro** con y sin matriz y mira cuál se ve natural. **Sorpresa común:** incluso con `CaptureColorPrimaries = s-gamut3.cine`, en Sony (a6700) la matriz suele meter **tinte cian**, y **sin matriz** se ve natural. Con `rec709` la matriz mete **rosa/magenta**. → En la práctica, **default = SIN matriz**; usa `--matrix` solo si el frame neutro con matriz se ve mejor (otra cámara/flujo).
- **Audio**: el source Sony es **PCM (LPCM)**. `-c:a copy` NO funciona en MP4 → reencodear: **AAC** para `.mp4`, **PCM s16le** para `.mov`.

## Salida (por extensión en `grade_video_slog3.py`)
- `.mov` → **ProRes 422 HQ 10-bit** (pipe 16-bit `rgb48le`, audio PCM). Mezzanine para editar; el pipe 16-bit preserva el grade en float (menos banding).
- otra ext → **H.264 CRF 16 8-bit + AAC**. Entrega/redes.

## Análisis objetivo (no graduar a ojo)
Medir en un frame representativo (con cara si la hay):
- **Señal S-Log3**: mediana del code value. Gris 18% en S-Log3 ≈ **0.41**; blanco 90% ≈ 0.61. Si la mediana << 0.41 → footage **sub-expuesto** (midtones turbios, poco color; ej. ~0.35 ≈ ½ stop bajo).
- **Piel**: objetivo **~55-70 IRE**. Footage sub-expuesto deja la cara ~40 IRE → se ve **pálida/plana**. *El fix de "pálido" casi siempre es exposición de midtones/piel, NO subir saturación.*
- **WB**: R−B en midtones (>0 cálido). S-Log3 daylight suele venir cálido → no agregues `temp` de más (empuja a naranja).
- **Altas luces**: % cerca de clip. Si ya hay clip, sube midtones con rolloff (`hi_protect`) en vez de exposición global bruta.

## Gotcha crítico: `adaptive_skin` bloquea des-saturar la piel
`adaptive_skin=True` **dosifica a la baja** la corrección de piel cuando detecta piel ya cálida/saturada → un `skin_sat` negativo casi no aplica.
**Solución para des-saturar/des-naranja una piel ya saturada:** `adaptive_skin=False` + `skin_sat` negativo + `skin_warm` negativo (enfría: R−, B+). (Ej. real: bajó piel de 45%→35% sat y R−B de 80→50.)

## 8-bit (mejores prácticas)
- Ajustes **chicos y por capas**; **no** revientes la saturación global (banding en cielo/degradados).
- El mayor impacto en "se ve plano" es **exponer la cara a ~60 IRE**, luego contraste, y al final saturación moderada.
- Exponer **a la derecha en cámara** reduce ruido/banding. **10-bit 4:2:2** (XAVC S-I/S 10-bit, o XAVC HS si la tarjeta es lenta) aguanta muchísimo más que 8-bit → recomiéndalo.

## Presets (en `grade_video_slog3.py`, override por clip con `--P`)
- **`a6700_daylight`** — natural-premium para S-Log3 daylight 8-bit subexpuesto: sube midtones/piel (exposure 1.45), contraste, piel des-naranja. (`adaptive_skin` off para poder des-saturar la piel.)
- **`cine`** — look cinematográfico: teal-orange, contraste filmico, **+color** (sat 1.15), piel natural. `exposure=1.0` para material bien expuesto (subir por `--P` si viene oscuro).

## Textura de cine (grano + halación + viñeta) — paso aparte por ffmpeg
El "feel cine" en COLOR lo da el preset `cine`; la **textura** (lo que más sube la sensación de "calidad") se agrega DESPUÉS sobre el clip graduado:
```bash
ffmpeg -i graded.mov -vf "format=gbrp,split=2[b][h];\
[h]curves=all='0/0 0.62/0 0.78/0.45 1/1',gblur=sigma=20[bl];\
[b][bl]blend=all_mode=screen:all_opacity=0.30[g];\
[g]vignette=PI/6,noise=alls=8:allf=t,format=yuv420p" \
-c:v libx264 -crf 16 -preset medium -c:a copy final.mp4
```
Sube/baja `all_opacity` (halación), `noise=alls=` (grano), `vignette` a gusto. Ojo: el grano infla el bitrate.

## No re-esperar (4K es lento en Python): bakear a LUT
El grade frame-by-frame en Python es lento (peor en 4K: ~varios min/clip). Para reuso/velocidad:
1. **Bakea el look a un `.cube`** (corre `grade()` sobre un lattice 3D de valores S-Log3, neutralizando los pasos espaciales — máscara de piel y water-protect — porque no caben en un LUT).
2. Aplícalo en **segundos** con `ffmpeg -vf "scale=...:in_range=full:in_color_matrix=bt709,format=rgb48,lut3d=look.cube"` (rápido incluso en 4K), o cárgalo en el editor por capa de video.
3. **Edita primero** (cortes/B-roll/animaciones) y aplica el LUT **solo a las capas de cámara** (B-roll/gráficos no son log).
- **Caveat**: un LUT 3D NO reproduce la corrección de piel por **máscara** (espacial). Captura el resto (WB, exp, gamma, rolloff, contraste, split, sat global). Para piel exacta por máscara → pipeline Python (reservarlo para tomas clave de cara).

## Flujo end-to-end recomendado
1. `grade_video_slog3.py CLIP.mp4 --preset cine --out CLIP_709.mov` (o bakea LUT y aplica con lut3d para los demás → segundos).
2. (Opcional) cadena de textura de cine.
3. Edita los `_709`: cortes, juntar, B-roll, animaciones, captions. Export final único — ProRes para master, H.264 para redes.
