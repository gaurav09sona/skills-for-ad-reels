# Parámetros del grade y recetas

Tabla de parámetros de `LOOK` (override por foto/clip con `--P '{...}'`) y soluciones a
problemas comunes. Todos los valores son los del LOOK base natural-premium.

## Tabla de parámetros

| Parámetro | Default | Qué hace | Subir → / Bajar → |
|---|---|---|---|
| `temp` | 0.045 | Calidez WB (R↑, B↓) | + más cálido / − más frío |
| `tint` | -0.004 | Magenta(+)/verde(−) | neg neutraliza magenta de sombras |
| `exposure` | 1.30 | Ganancia lineal global | **el ajuste #1 por foto** |
| `black` | 0.003 | Punto de negro (resta lineal) | + negros más profundos |
| `shadow_gamma` | 0.58 | Gamma de sombras (rescate contraluz). 1.0 = off | más bajo = levanta más la cara/sombra |
| `shadow_lift` | 0.25 | Lift fino por luminancia | + abre sombras |
| `shadow_range` | 0.22 | Hasta qué luminancia llega el lift | + alcanza tonos más altos |
| `hi_protect` | 0.85 | Rolloff filmico de altas | + protege más (más hombro) |
| `contrast` | 0.20 | S-curve en display | + más contraste |
| `pivot` | 0.42 | Pivote del contraste | dónde gira la curva |
| `sat` | 1.06 | Saturación global | + más saturado |
| `vibrance` | 0.10 | Sat en tonos poco saturados | + vivacidad sin reventar saturados |
| `skin_warm` | 1.0 | Corrección cálida activa en piel (R+/B−) | + más cálida la piel |
| `skin_lift` | 0.06 | Aclarado leve de piel | + cara más clara |
| `skin_sat` | 0.13 | Saturación sana de piel | + piel más viva (cuidado con rojizo) |
| `shadow_warm` | 1.0 | Calienta sombras por luminancia (mata rebote azul) | + más cálidas las sombras |
| `shadow_warm_range` | 0.45 | Hasta qué luminancia calienta | + alcanza medios |
| `split_shadow` | (1.018,1.002,0.985) | Tono de sombras (RGB mult) | cálido por defecto |
| `split_high` | (0.998,1.000,1.006) | Tono de altas (RGB mult) | frío sutil por defecto |
| `water_protect` | true | Evita que azul de agua/cielo se sobre-sature/vire | false para desactivar |
| `adaptive_skin` | true | Autorregula corrección de piel según lo cálida/saturada que ya esté | false para forzar valores fijos |

## Recetas de problemas comunes

**Foto muy oscura / subexpuesta** → subir `exposure` (1.3→1.6+). Si es contraluz y la cara queda en silueta, además bajar `shadow_gamma` (0.58→0.52) para levantar el rostro sin tocar altas.

**Cara a contraluz fría / lavanda / púrpura** → subir `shadow_warm` (1.0→1.4) y/o `skin_warm` (1.0→1.3). El `shadow_warm` actúa por luminancia (no por hue), así que atrapa piel fría que la máscara de hue no detecta.

**Piel rojiza / sobre-saturada (cara al sol de frente)** → confiar en `adaptive_skin` (debería dosificar solo); si persiste, bajar `skin_sat` (0.13→0.0) y `skin_warm` (1.0→0.4). Opcional bajar `sat` global (1.06→1.0).

**Altas luces quemadas (cielo/destellos)** → subir `hi_protect` (0.85→0.95) y/o bajar `exposure`. El rolloff es filmico, comprime el hombro sin clip duro.

**Negros lavados / imagen plana** → subir `black` (0.003→0.006) y `contrast` (0.20→0.26). Si vino de un `shadow_gamma` agresivo, subirlo un poco (0.58→0.62).

**Magenta/púrpura en sombras y cielo** → bajar `tint` (más negativo, p.ej. -0.008).

**Agua/cielo vira a turquesa o se sobre-satura** → `water_protect` true (default). Si aún satura, bajar `sat`/`vibrance`.

**Verde enfermizo en piel** → bajar `tint` no; el verde de piel viene de empujar `skin_warm` con poco rojo — revisar que la máscara de piel atrape la cara (necesita V>25, R dominante). Si la piel es muy oscura, primero levantarla con `exposure`/`shadow_gamma`.

## Cómo está implementada la máscara de piel

Detecta hue rojizo-naranja (H≤35 o ≥172 en OpenCV), sat 12–210, V>25, con R como canal
dominante (`R≥G*0.95 & R≥B*0.80` — el factor 0.80 en B permite atrapar piel con rebote azul
ligero). Se suaviza con GaussianBlur σ=4. La corrección de piel (warm R+/B−, lift, sat) se
aplica ponderada por esa máscara. Con `adaptive_skin` ON, `skin_sat`/`skin_warm`/`skin_lift`
se escalan según la saturación y calidez media ya presentes en la piel detectada.

## S-Log3 / S-Gamut3.Cine (Sony)

`--input slog3` (en `grade.py` y `grade_video.py`) aplica, antes del grade: decode de la curva
S-Log3 a scene-linear (`slog3_decode`, gris 18% en code 420) + matriz S-Gamut3.Cine→Rec.709
(`_SG3CINE_TO_709`). Resultado: lineal con primarios sRGB/709, listo para `grade()`.

**Parámetros de arranque para S-Log3** (ya viene bien expuesto, no necesita el rescate de RAW):
`{"exposure":1.0,"shadow_gamma":1.0,"shadow_lift":0.12,"shadow_warm":0.4,"contrast":0.16,"black":0.004}`.
Subir `contrast` y `black` para devolver punch (el log es muy plano). El rolloff de altas ya
absorbe el enorme rango del log.

**Rango legal vs full:** algunos clips S-Log3 en 8-bit están en rango legal (16-235). Si tras
`--input slog3` la imagen sale lavada/baja en contraste de forma uniforme, expandir el rango:
en `grade.py`, `slog3_to_linear709(img, expand_range=True)`. Desde el CLI no hay flag directo aún
— editar la llamada o pre-expandir con ffmpeg. La mayoría de cámaras Sony en 8-bit graban full range.

**Validación obligatoria:** no existe forma de confiar el look de S-Log3 sin ver un frame real
graded. Renderizar un `--preview` corto y leerlo SIEMPRE; ajustar exposure/contrast/black según
la cámara y exposición concretas.

## Notas de video

`grade_video.py` aplica el mismo `grade()` por frame (entrada sRGB → lineal → grade → sRGB),
así que el look es idéntico al de las fotos. No usa los datos RAW (el video ya viene en 8-bit
sRGB), por lo que hay menos margen de recuperación de altas/sombras que en RAW — ajusta
`exposure`/`hi_protect` con eso en mente. `--scale` baja resolución para iterar rápido;
quítalo para el render final.
