# Videos en 3D (el método de «Behind the Screen 3D»)

Junior, 7 dic 2026, al aprobar el video: «excelente video, cada vez que
quiera un video nuevo 3D, quiero que tengas esto en cuenta. Está increíble».

Este es el método que llegó ahí. Para cualquier video 3D nuevo se usa
completo. El proyecto de referencia, que se copia y se adapta, es
`scripts/video/judo-behind-3d-en/` (LEEME.md, guion.md, voz-escenas.md y
direccion-de-arte.md).

## 1. La base técnica

- **Herramientas:** HyperFrames 0.10.7 con Three.js.
  - Cada escena es un archivo `hf/assets/js/esc-*.js` con una función
    `update(t)` determinista: el mismo segundo da siempre el mismo cuadro.
  - Los cortes y sus fundidos se ponen en `escenas.js`.
- **Estilo:** muñecos de juguete (cabeza grande, plástico mate), luz arreglada
  sin partes quemadas, sombras de contacto y el morado de la marca. No se usan
  personajes de catálogo con esqueleto: Junior los probó y no le gustaron
  (4 dic).
- **Vista previa:** `cd hf && python3 -m http.server 8790` y
  `index.html?solo=<escena>&t=<segundo>`.
- **Render:** `HYPERFRAMES_RENDER_DETACHED=1 setsid nohup bash -c 'npx --yes hyperframes@0.10.7 render --workers 3 -o <mp4> > <log> 2>&1; echo FIN $? >> <log>' &`.
  Tarda unos 90 min por 1:38 de video, así que el servidor se apaga durante
  el render. Al arrancar se traba y sigue con 1 worker por pantallazos, a unos
  14 cuadros por minuto: es lo normal, no se para (CEREBRO, sección 10).
- **Armado:** `python3 armar.py <render> <salida>` saca tres cosas:
  - la versión de máxima calidad;
  - la liviana para la Biblioteca, de menos de 20 MB;
  - la portada.

## 2. Voz, subtítulos y sonido

- **Voz:** la de Junior en ElevenLabs («Junior English» o la española),
  **informativa**: parejo, de quien explica, sin actuación. Se graba un clip
  por escena.
- **Ritmo, que no se haga lento** (Junior, 10 dic, después de Delivery Rush,
  que duró 86.7 s): «no lo hagas tan lento».
  - La voz va un poco más rápida que la natural (speed 1.1 en ElevenLabs) y
    se escucha antes de seguir.
  - Entre un clip y el siguiente, como mucho 0.15 s de silencio.
  - Cada escena cambia de plano o de acción cada 2 a 3 s; ningún plano se
    queda quieto esperando la voz.
  - Si el texto del cliente da para más de 75 s, se propone acortarlo antes
    de grabar.
- **Subtítulos:** se generan con `subtitulos.py`, usando los tiempos por
  palabra (`voz-palabras.json`).
  - Uno a la vez. Dentro de una frase, el cambio entre subtítulos es
    instantáneo, sin cuadro vacío. Se comprueba con `revisar-subs.cjs`:
    «dobles 0 / vacios 0».
  - Ninguno dura menos de 0.8 s. Ninguno entra más de 2 cuadros tarde ni se
    va antes de que termine su palabra.
  - Sin una palabra sola en la última línea ni un resaltado partido entre
    dos subtítulos.
  - Viven en la franja y 1040 a 1210. Si en una escena la acción cae ahí, el
    subtítulo de esa escena se baja, sin pasar de y 1540.
- **Sonido:** música propia y efectos en `mezcla.py`.
  - La mezcla queda en −16.7 LUFS y pico −1.5.
  - Se arma la versión con voz y otra sin voz para la Biblioteca.
  - Ningún efecto puede tapar la voz. Se mide comparando la pista de voz con
    la de efectos: ningún efecto sube a menos de 6 dB por debajo de la voz
    mientras se habla.
  - Si una escena cambia de tiempos, se mueven sus efectos.

## 3. Que nada choque (lo que más costó)

- **Medición en pantalla:**
  - Cada contacto se mide **en pantalla**: se dibuja cada objeto solo, se
    saca su silueta cada 1/30 s y se cuentan los píxeles pisados.
  - El resultado tiene que ser 0, con 2 px de aire o más.
  - La medida en 3D sola no alcanza, porque algo puede ir delante y taparse
    en la imagen.
  - La excepción es lo que de verdad va detrás de algo (una persona detrás
    de una baranda).
- **Engranajes:** salen siempre de `hf/assets/js/engrane.js`.
  - Ruedas de dibujo animado con 16 dientes o más, cortos, anchos y de cabeza
    plana.
  - Ejes a la suma de los radios de paso, fase con `fase()` y todas en el
    mismo plano, de frente a la cámara.
  - Sin bisel y sin sombra de una rueda sobre otra.
  - Pocos dientes en punta parecen estrellas y el ojo los lee encimados
    aunque la medida diga 0 px: costó cinco rondas.
- **Manos:** agarran por el borde, con dedos visibles. No atraviesan tablas,
  hojas ni objetos, y no hay poses que se lean como un gesto feo (pulgar
  abajo).
- **Pies:** pisan la huella del escalón o del piso (0 a 1 cm), sin hundirse
  ni flotar.
- **Nada aparece de golpe:** todo crece, cae o entra en 0.3 a 0.5 s o más.
- **Encuadre:**
  - nada en los 220 px de arriba, los 380 px de abajo ni la franja derecha de
    botones (x > 960);
  - la cámara no roza a nadie y no pasa por detrás de objetos que llenen el
    cuadro;
  - ningún cuadro queda casi vacío.

## 4. El auditor, hasta «se puede entregar»

1. Se renderiza, se arma y se lanza el agente `auditor-video` (está en
   `.claude/agents/`).
   - Recibe el MP4, el guion, los cortes, el pedido y
     `docs/vendito/decisiones.md`, para que no marque como falla lo que
     Junior ya decidió.
   - No se le dice qué se arregló: así no se ancla.
2. Si dice «no se puede entregar», se escribe una hoja de ronda
   (`scratchpad/brief-rondaN.md`) y se reparte por archivo:
   - un agente por escena;
   - ninguno toca el archivo de otro;
   - cada uno entrega su tabla de píxeles pisados y su hoja de cuadros.
3. **Regla de cada ronda:** no romper lo que ya pasó. Cada agente compara su
   escena entera, cada 0.5 s, con las hojas de la auditoría anterior.
4. **Si una falla vuelve en dos auditorías seguidas,** Vendito la mira en el
   video con sus propios ojos antes de mandar otra ronda: la medida puede
   estar midiendo otra cosa que lo que ve el ojo.
5. **Con «se puede entregar»:**
   - se sube a la Biblioteca (`docs/BIBLIOTECA.md`) con su portada, el
     guion, el guion de voz, el pie de video, los clips de voz y la música
     sin voz;
   - se publica en master.

Behind the Screen 3D necesitó 15 pasadas del auditor. Con este método desde
el principio deberían ser muchas menos: la mayoría de las rondas se fueron
en choques y engranajes que hoy ya tienen regla.
