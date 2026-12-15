# EDUCATIVO — motion graphics limpios (tutorial tipo Sonnet 5 / "la bóveda")

> 📌 **Lee también `references/motions-comun.md`** — reglas que aplican a TODOS los motions:
> el frame relativo dentro de `<Sequence>`, elección de música por banda vocal, ducking,
> b-roll horizontal en vertical, corte de subtítulos por frase y el gate de huecos.


Toma una **sección corta** de un video ya fluido y la monta en **Remotion** a **pantalla completa**, limpia y profesional: header fijo GRANDE centrado, subtítulos karaoke, chips de palabra clave, íconos chicos agrupados sin tapar la cara, cambios de plano suaves y SFX puntuales. Trabaja por segmentos y al final **empalma**.

`<SKILL>` = `~/.claude/skills/agente-editor-videos`. Plantilla: `<SKILL>/templates/EducativoEdit.tsx`.

## Constantes
- Marca: negro `#0a0a0a`, blanco `#ffffff`, naranja `#FF6A00`; sans-serif heavy (Helvetica/SF).
- **SFX reales de Dante**: copia `<SKILL>/sfx/pop.wav` y `<SKILL>/sfx/shutter.wav` a `<ASSETS>/sfx/` (pop=íconos, shutter=chips).
- Imagen/transparencia igual que dinámico (GPT Image 2 → `bria/remove-background`). FPS = el de la fuente.

## Orientación
Full-frame en ambas. **9:16 (típico)**: header arriba, subtítulos a media-baja altura, chips justo arriba de los subtítulos, íconos chicos en la zona baja (altura del pecho). **16:9**: header arriba, subtítulos abajo, chips sobre ellos, íconos a los lados bajos. Nada tapa la cara.

## Fases
0. **Insumos**: video fluido + sección + **título del header** (kicker + línea blanca + línea naranja, ej. "NUEVO / CLAUDE / SONNET 5").
0.5. **Bootstrap Remotion** (igual que dinámico; crea `assets/{iconos,logos,capturas,sfx,clips}`).
1. **Analizar**: palabras con timestamps → `captions.json` word-level `{fps, words:[{t,e,w}]}`; frames de muestra (cara libre); beats (frase → chip → ícono; marca tiempos de cambio de plano).
2. **Plan + ⭐ CHECKLIST DE ASSETS (gate)**: plan beat por beat + **yo genero** (íconos chicos, con prompt) vs **tú subes** (logos/capturas, dile archivo+subcarpeta). Nunca asumas que un asset existe.
3. **Generar assets**: íconos con `<SKILL>/scripts/gen_icon.sh`; SFX = copiar los reales `cp <SKILL>/sfx/pop.wav <SKILL>/sfx/shutter.wav <ASSETS>/sfx/`.
4. **Construir + preview**: extrae el clip (`_enh.mp4` si mejoraste audio); copia `EducativoEdit.tsx` → `<RMT>/src/<Slug>.tsx` (set `CLIP`, `HEADER_KICKER/A/B`, `ICON_TIMES/CHIP_TIMES/SHOTS/CUTS`, los `<Floaty>`/`<Chip>`); coloca `captions.json` junto a la composición; regístrala en `Root.tsx`; render de **stills**, mosaico, itera. **Gate:** muestra a Dante.
5. **Render final + empalme**: igual que dinámico — Remotion alarga el audio ~3s → recorta al largo conservando voz+SFX (NO remuxear con el clip). Empalme en una pasada.

## Reglas propias
- **Full-frame + cambios de plano suaves** (zoom in/out) para que no se vea estático; **header GRANDE y centrado**.
- **SFX**: `pop.wav` SOLO al aparecer íconos; `shutter.wav` al aparecer chips. **Escalona íconos y chips ≥0.3s** para que no se encimen los sonidos. Recorta cada SFX a su parte audible.
- **Layout**: nada tapa la cara; todo apilado en la zona baja sin superponerse (ícono en el pecho → chip → subtítulos, a media altura). Chips SIEMPRE arriba de los subtítulos.
- **Hooks React**: nunca `useWin`/`useCurrentFrame` en condicionales del JSX; hoistéalos a variables.
