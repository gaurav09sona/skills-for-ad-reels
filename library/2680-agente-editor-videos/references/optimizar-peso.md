# OPTIMIZAR — bajar el peso sin perder calidad

Baja los MB conservando **resolución y fps**, recomprimiendo con **CRF** (calidad constante).

## ⛔ El audio NO se recomprime


**Siempre `-c:a copy`.** Verifica que quedó idéntico:
```bash
A=$(ffmpeg -v error -i orig.mp4 -map 0:a -f md5 - 2>/dev/null)
B=$(ffmpeg -v error -i opt.mp4  -map 0:a -f md5 - 2>/dev/null)
[ "$A" = "$B" ] && echo "✓ audio idéntico bit a bit"
```

```bash
ffmpeg -y -i entrada.mp4 -c:v libx264 -crf 22 -preset slow -pix_fmt yuv420p \
  -c:a copy -movflags +faststart salida.mp4
```

## Cuánto margen hay
Mira el **bitrate de video**, no el peso:
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=bit_rate -of csv=p=0 video.mp4
```
| Origen típico | Bitrate | Margen |
|---|---|---|
Export directo de cámara/móvil 1080p | 10–12 Mbps | **−60/65%** |
Render de Remotion a CRF 18 | 3.5–4 Mbps | **−45/50%** |
Ya optimizado | 1.5–2 Mbps | poco — **avísalo, no fuerces** |

## Guía de CRF
**18** casi lossless · **21-22** punto dulce · **23-24** bien para pantalla · **26+** se nota.

## Cuando hay un objetivo de peso (WhatsApp: 25 MB)

**No comprimas el archivo ya optimizado** — eso añade una segunda generación de pérdida. **Vuelve al original** y sube el CRF.

**El truco: sube el CRF pero baja el preset.** `veryslow` recupera casi toda la calidad que pierdes al subir un punto de CRF:

| Ajuste | Peso | PSNR |
|---|---|---|
CRF 21 + `slow` | 28.7 MB | 45.20 dB |
**CRF 22 + `veryslow`** | **22.9 MB** | **44.72 dB** |

**−5.8 MB por 0.48 dB.** Tarda más en encodear, pero eso da igual.

## ⚠️ H.265 solo si Dante lo pide
Baja otro 30-40%, pero falla en equipos viejos y en WhatsApp Web. Para algo que se manda y no controlas quién abre, **no vale el riesgo**. Dilo si lo propones.

## Verificación de calidad — con datos, no de ojo
```bash
ffmpeg -hide_banner -nostats -i opt.mp4 -i orig.mp4 -lavfi "[0:v][1:v]psnr" -f null - 2>&1 | grep -oE "average:[0-9.]+"
ffmpeg -hide_banner -nostats -i opt.mp4 -i orig.mp4 -lavfi "[0:v][1:v]ssim" -f null - 2>&1 | grep -oE "All:[0-9.]+" | tail -1
```
**PSNR > 40 dB** y **SSIM > 0.98** = diferencia imperceptible.

Y además **un crop 1:1 sin escalar** de la zona más fina:
- Video con **texto/subtítulos** → recorta la banda del texto (es lo primero que se degrada).
- Talking head → pestañas, pelo, textura de piel.
- Pantalla compartida → nombres de archivo, etiquetas de 11 px.

```bash
ffmpeg -ss T -i orig.mp4 -frames:v 1 -vf "crop=700:190:10:1030" o.png
ffmpeg -ss T -i opt.mp4  -frames:v 1 -vf "crop=700:190:10:1030" p.png
ffmpeg -i o.png -i p.png -filter_complex "[0][1]vstack" cmp.png    # y MÍRALO
```

## Reglas
- **Conservar resolución y fps.** Optimizar ≠ reescalar.
- **CRF, no bitrate fijo.** `-movflags +faststart` siempre.
- Si el ahorro es mínimo, **avísalo** en vez de forzar pérdida.
