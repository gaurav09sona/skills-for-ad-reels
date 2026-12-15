# UNIR — pegar clips grabados por partes

Une varios clips en uno solo **bien pegado** (sin glitch de imagen ni desfase de audio en las uniones). Para cuando grabaste por partes o cortaste al equivocarte.

## Cómo decide el script
- **Clips uniformes** (mismo codec/resolución/fps/pixfmt/audio) → concatena **sin recomprimir** (`-c copy`): lossless e instantáneo. Caso típico de pedazos de la MISMA grabación.
- **Clips distintos** → los **normaliza** (escala con letterbox al mayor tamaño, fps 30, audio 48k estéreo) y recomprime **CRF 18** (casi sin pérdida).

## Uso
```bash
<SKILL>/scripts/pegar.sh <salida.mp4> <clip1> <clip2> [clip3 ...]
# forzar recompresión (si la unión "copy" mostró un glitch en el empalme):
<SKILL>/scripts/pegar.sh --reencode <salida.mp4> <clip1> <clip2> ...
```

## Flujo
1. **Confirma el ORDEN** de los clips (el script respeta el orden que le pasas; nunca reordenes por nombre/fecha sin preguntar).
2. Corre `pegar.sh`. El log dice si fue **copy** (uniforme) o **recomprimido** (distintos) + el target.
3. **Verifica la unión**: duración de salida ≈ suma de las partes; revisa el/los punto(s) de empalme (sin salto de imagen ni audio corrido). Si algo falla en la unión copy → repite con `--reencode`.
4. Entrega el archivo unido.

## Notas
- Esto **solo pega**. Si además hay que quitar silencios/errores → luego pásalo por **CORTAR** (`references/cortar.md`).
- Si un clip no trae audio, el script avisa y esa parte queda sin audio — díselo a Dante antes.
- Requisitos: `ffmpeg` + `ffprobe`. Sin keys.
