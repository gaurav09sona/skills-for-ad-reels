# DINÁMICO — motion graphics energéticos (gancho/ad)

> 📌 **Lee también `references/motions-comun.md`** — reglas que aplican a TODOS los motions:
> el frame relativo dentro de `<Sequence>`, elección de música por banda vocal, ducking,
> b-roll horizontal en vertical, corte de subtítulos por frase y el gate de huecos.


Toma una **sección corta** de un video ya fluido y la monta en **Remotion** con alto dinamismo estilo YouTube moderno: reframe de cámara en cuadro flotante que salta lado a lado, texto kinético, íconos, whoosh/impact/flash. A Dante le encantó este nivel. Trabaja por segmentos y al final **empalma**.

`<SKILL>` = `~/.claude/skills/agente-editor-videos`. Plantilla: `<SKILL>/templates/DynamicEdit.tsx`.

## Constantes
- Marca: negro `#0a0a0a`, amarillo `#FFC107`, naranja `#FF6A00`, verde `#34D399`, morado `#A78BFA`; sans-serif heavy.
- Imagen: `openai/gpt-image-2/text-to-image` ($0.06) → transparencia SIEMPRE con `bria/remove-background` ($0.018).
- FPS = el de la fuente; la composición va al MISMO fps.

## Orientación (auto-detectar con ffprobe → `ORIENTATION="h"|"v"`)
- **16:9** → cámara en cuadro a un lado (alternando), texto/íconos al lado libre; full solo para punches.
- **9:16** → cámara en cuadro arriba (~55-60%), texto/íconos apilados abajo; punches a pantalla completa.

## Fases
0. **Insumos**: video fluido + sección (rango o "el gancho").
0.5. **Bootstrap Remotion** (solo si el proyecto no tiene): detecta carpeta con `package.json` que dependa de `remotion`; si no hay, `npx create-video@latest --yes --blank --no-tailwind motion`. Crea `<RMT>/public/assets/{iconos,logos,capturas,sfx,clips}`.
1. **Analizar**: rango exacto + palabras con timestamps; frames de muestra; lista de **beats** (frase → segundo → a qué cuadro salta la cámara → refuerzo/SFX).
2. **Plan + ⭐ CHECKLIST DE ASSETS (gate)**: plan beat por beat + lista explícita de **yo genero** (íconos, con su prompt, ~$0.08 c/u) vs **tú subes** (logos → `assets/logos/`, capturas reales → `assets/capturas/`, dile archivo+subcarpeta). Nunca asumas que un asset existe.
3. **Generar assets**: íconos `<SKILL>/scripts/gen_icon.sh "<slug>" "<prompt EN>" "<ASSETS>/iconos"` (revisa `wavespeed balance`); SFX base `<SKILL>/scripts/gen_sfx.sh "<ASSETS>/sfx"` (whoosh/impact/riser/pop).
4. **Construir + preview**: extrae el clip corto (`-ss/-to`, MISMO fps) → `<RMT>/public/<slug>_seg.mp4`; copia `DynamicEdit.tsx` → `<RMT>/src/<Slug>.tsx` (set `ORIENTATION`, `src`, beats); regístrala en `Root.tsx`; render de **stills** en los beats, mosaico, itera. **Gate:** muestra a Dante.
5. **Render final + empalme**: `npx remotion render <Comp> out/<slug>_raw.mp4`. Remotion alarga el audio ~3s → **NO remuxees con el clip** (perderías SFX): recorta al largo conservando voz+SFX (`ffmpeg -t <dur> -c:v copy -c:a aac`). Empalme `[antes]+[segmento]+[después]` en una pasada.

## Reglas propias
- **Reframe DESDE EL FRAME 0** (no full estático — es lo que más engancha).
- **Hooks React**: nunca llames `useWin`/`useCurrentFrame` en condicionales del JSX; hoistéalos a variables (si no, el render crashea aunque los stills pasen).
- **SFX**: whoosh en cada reframe, impact+flash+shake en punches, pop en chips (~0.4-0.6).
- Para el empalme, si corregiste el EDL del fluido, re-renderiza el fluido completo primero y avisa que tarda.
