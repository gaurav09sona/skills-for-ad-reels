# Reels de T-ECO Group: contexto y reglas

Fuente: `LEEME.md` del paquete `teco-videos.tar.gz` (subido el 6 nov 2026). Se completó con lo que se extrajo de t-ecogroup.net y slide.cloudteco.com.

## Dónde está cada cosa
- **Brand kit** (logos, colores, tipografías, componentes, capturas de referencia): artefacto Design System "T-Eco Group — Brand Kit", https://claude.ai/artifact/1bBMjoeBbvbQPYxxTBAToT. Incluye además el isotipo vectorial original (`teco-isotipo.svg`, de slide.cloudteco.com/assets/logo.svg).
- **Banco de contenido para reels** (misión, programa, proyectos, cifras, frases, ideas): https://claude.ai/artifact/S2hoKVo9Pf1pjgwXypgJUq
- **Carpeta de referencias en la Mac del usuario**: `/Users/a1/Documents/clientes/Teco/teco referencias/` (ver catálogo abajo).
- **Proyectos HyperFrames** (en el paquete `teco-videos`, carpeta `proyectos/`):
  - `teco-jovenes`: **la versión más reciente**. Muestra a los jóvenes trabajando y construyendo proyectos reales. Dura 22,8 s.
  - `teco-millennial`: parte de la misma base, enfocada en proyectos para empresas.
  - `teco-genz`: túnel 3D con Three.js y marquee; cierra con el logo plano y efecto glitch.
  - `teco-reel`: el primer reel, con fotos reales.
  - `teco-demo`: prueba de transiciones.
- Skills de HyperFrames en `skills/` del paquete. Para instalarlas en Claude Code: `npx hyperframes skills update`.
- **Bang Motion** (https://github.com/bangtutorial/bang-motion, MIT): skill de motion graphics que entrega un solo `index.html` que se reproduce como video (aperturas, promos, tipografía cinética, explainers en 16:9 o 9:16). Exige un *style brief* antes de escribir código y tiene reglas "anti-PPT". El SKILL.md está en indonesio. Para instalarla en Claude Code: `/plugin marketplace add bangtutorial/bang-motion` y luego `/plugin install bang-motion@bang-motion`. Exporta a MP4 frame a frame con `scripts/export-frames.mjs` (puppeteer + ffmpeg). Por defecto carga GSAP y las fuentes desde CDN; para T-ECO se usan los archivos locales de `assets/lib` y `assets/fonts`.
- Fotos originales en `../fotos-reales`, `../fotos-con-jovenes` y `../fotos-proyectos`. **No venían en el paquete.** Tampoco venían el video ni las fotos del brand kit.

## Catálogo de la carpeta "teco referencias"
**`fotoso/`**: 33 fotos profesionales de cámara (5520×3680, unos 10 MB cada una). 25 horizontales y 8 verticales.
- **Laboratorio, jóvenes en las computadoras**: _DSC3093, 3096, 3099 (pared "make it"), 3102, 3104 (chica de amarillo frente a la PC), 3106 (señalando la pantalla), 3107 (chicos programando), 3277 (vertical)
- **Modelado 3D en Blender (pantallas)**: _DSC3264, 3267, 3268 (v), 3271 (v), 3288 (v), 3290 (v, dos monitores), 3293 (v), 3295 (v)
- **Retratos y emoción**: _DSC3092 (chica de amarillo), 3254 y 3256 (dos chicas riendo), 3266 (chica inclinada), 3276 (v, corazón con las manos), 3301 (chico de pelo rizo sonriendo), 5983 (pensando frente a la laptop)
- **Colaboración**: _DSC5818 (dos chicos con un celular), 6121 (dos personas, una con gorra)
- **Sofá amarillo y grupos**: _DSC3300 (grupo grande, pared de madera), 5942 (dos en el sofá), 6033 (acostado en el sofá), 6146 (tres en el sofá), 6185, 6188, 6189 y 6194 (grupo en el sofá, variantes)

**Importante:** en _DSC3096, _DSC3099 y _DSC3102 aparece una estudiante menor de edad (suéter gris, de perfil). No puede salir en ninguna pieza: recórtala o usa otra foto.

**`videos/`**: reels anteriores, todos de 1080×1920 salvo el de WhatsApp.
- `TC video 6.mov` (24,7 s): tipografía cinética sobre fotos: "No importa cuántas veces… sino cuánto puedes aprender…", "En T-ECO somos apasionados / influyentes / ingeniosos / amigables / imperfectos…", cierre "¿Listo para crear el futuro?".
- `video para teco.mov` (17 s): reel de marca con "El talento que el futuro necesita", 6 meses, "Lo que hacemos", **502+ graduados y 65%** de inserción, y "Somos TECO Academy".
- `WhatsApp Video 2026-11-04 at 12.09.55 (1).mp4` (24,4 s, 576×1024): "¿Cómo demuestras lo que sabes? Lo construyes. Con sus propias manos", íconos flat, círculo de foto y "CREA".
- `teco-videos.tar.gz`: el mismo paquete que se subió antes.

## Comandos (desde la carpeta de un proyecto)
```
npx --yes hyperframes@0.8.217 check
npx --yes hyperframes@0.8.217 snapshot --at 1,5,10
npx --yes hyperframes@0.8.217 preview
npx --yes hyperframes@0.8.217 render -o ../../salida.mp4
```

## Reglas de marca (decisiones del usuario)
- Tamaño de reel: **1080 × 1920 px (9:16)**.
- Logo: siempre el PNG original (`assets/teco-logo.png`). Nunca redibujarlo ni deformarlo. Al final va el logo plano, **no 3D**.
- El programa dura **6 meses** (no 8). Ojo: t-ecogroup.net y la presentación todavía dicen 8 meses.
- Personas: siempre superpuestas sobre **fotos reales** del espacio de T-ECO. Nada de espacios inventados, pantallas con texto legible ni logos ajenos.
- Imágenes generadas: con la CLI de Codex, no con la app de escritorio. Comando: `codex exec --skip-git-repo-check --sandbox workspace-write -C <carpeta> "Lee PEDIDO.md y cumple exactamente lo que pide"`.
- Formato vertical 1080×1920. El texto va dentro de la franja de 168 a 1330 px de alto.
- Colores: navy #082567 / #0B2D7A, naranja #F8A51B, verde #6CC24A, fondo claro #F5F3EE. Si el texto naranja va sobre fondo claro, usar #A35C00.
- Tipografías locales: Poppins (TecoDisplay), Montserrat (TecoUI) y JetBrains Mono (TecoMono).
- Mensaje actual: los jóvenes trabajan y construyen proyectos reales. Cierre: "¿Quieres construir? Únete a T-ECO." + t-ecogroup.net.
- Cifras: el sitio dice 502+ graduados y **70%** de inserción laboral; un reel anterior dice **65%**; la presentación dice +423 formados y **48%**. Falta definir cuál es la oficial.

## Reels hechos con Claude
- **"Aquí se viene a construir"** (6 nov 2026, v3): 15 s, estilo Bang Motion. El sol del logo es el hilo conductor: cae, se abre como ventana a las fotos, la cámara lo atraviesa y termina en su lugar dentro del logo. Usa la música que el usuario sacó de un edit de TikTok, alargada a 15 s con un empalme en compás. Es una canción comercial, así que Instagram podría silenciarla.

## Audio
- Música: "Familiar Roads" de Tanner Helland (CC BY 4.0). Poner "Música: Tanner Helland" en la descripción del post.
- Efectos de sonido en `assets/sfx` (licencia Pixabay). Volumen final alrededor de −16 LUFS.

## Reglas técnicas de HyperFrames (ya causaron errores)
- Cada clip lleva `class="clip"`, `data-start` y `data-duration`. Las subcomposiciones van en `compositions/*.html` dentro de `<template>` y se registran en `window.__timelines["id"]`.
- No usar `transform` en CSS sobre elementos que anima GSAP; usar `fromTo`. El estado oculto inicial va en CSS, no en `tl.set` en 0.
- Nada de CDN: gsap y three están en `assets/lib`. Con Three.js, dibujar la escena según `tl.time()` (onUpdate + evento `hf-seek`) y usar un aleatorio con semilla.
- Contraste: no usar naranja ni verde como texto sobre fondo claro; usar #A35C00 o navy.
