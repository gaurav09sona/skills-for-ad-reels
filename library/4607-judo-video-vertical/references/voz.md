# Guion para voz

Cuando el dueño (o un locutor) va a ponerle su voz al video. Lo pidió Junior
para los videos de JuditoADS: "dame un guion que concuerde con el timing de
las imágenes, para ponerle mi voz detrás, y ayúdame con el tono".

## El guion

**Una línea por escena, con el tiempo exacto.** La voz va con lo que se ve:
- si en pantalla aparece "Tú decides", la voz dice "tú decides" en ese
  segundo;
- si el marco salta a la segunda opción, la voz nombra la segunda opción en
  ese momento.

| Tiempo | Lo que se ve | Tu voz | Cómo decirlo |
| --- | --- | --- | --- |
| 0:00 – 0:03 | La moneda de 5¢ | **Te llegué por menos de cinco centavos… con dos dólares al día.** | Con picardía, sonriendo. |

- **Ritmo:**
  - unas 6 sílabas por segundo en un anuncio y 5 en un video que explica;
  - cuenta las sílabas de cada línea y compáralas con lo que dura la escena.
    Si no cabe, recorta la frase, no la escena.
- **Una frase puede empezar medio segundo antes del corte** (la voz adelanta
  lo que viene), pero no más.
- **La voz no tiene que repetir el texto de la pantalla.** Puede decir lo mismo
  con otras palabras o completarlo, pero no contradecirlo.
- **Los números se escriben como se dicen:** "cinco centavos", "veinte
  dólares", "catorce días".
- **Verdad:** lo mismo que el texto (`reglas.md`). Si el texto que manda el
  cliente trae algo que no se puede sostener, se cambia y se le dice por qué,
  en una sección "Lo que cambié de tu texto".
  - Ejemplos de JuditoADS: "en tiempo real" quedó fuera; "con solo Instagram"
    se corrigió a "página de Facebook".

## Los tiempos salen del video final

**Los tiempos del guion se sacan de `salida/escenas.json` del video ya
armado, no del storyboard.** El guion del video 2 de JuditoADS salió de un
corte anterior: cuando se puso la voz, «Si llegaste hasta aquí» caía un
segundo antes de su escena y el gancho no cabía en su moneda.

1. Copia cada inicio de escena a `voz.json`, con su frase:
   `{"t": 0.0, "texto": "Te llegué por menos de cinco centavos."}`.
2. `python3 calzar-voz.py voz.json --guion` mide cada frase contra su escena
   (sílabas ÷ 5,5 por segundo) y avisa las que no caben. Se recorta la frase,
   no la escena.
3. El mismo comando escribe los bloques para ElevenLabs con las pausas
   (`<break>`) que calzan. Cada pausa se mide desde donde termina la frase
   anterior: si se midiera desde el inicio de su escena con un mínimo fijo,
   el atraso se sumaría frase tras frase (al video 2 le pasó: 1,2 s en un
   solo bloque). La columna «sale» tiene que coincidir con la escena.
4. **Para ElevenLabs, un clip por escena, no bloques** (lección del 14 de
   noviembre de 2026: el guion en bloques con pausas calzó con la voz de
   prueba y se desfasó con la voz clonada de Junior, porque cada diferencia
   de ritmo se suma dentro del bloque). En `voz.json` cada bloque lleva una
   sola frase, sin `<break>`. El guion dice de cada clip su segundo de inicio
   y su largo máximo, con su nombre de archivo (`NN_SSS.s_dos-palabras.mp3`).
5. **Se escribe para la voz real, no para la de prueba:** ElevenLabs
   Multilingual v2 habla a unas 3,3 a 4,3 sílabas por segundo en inglés. Se
   pone `"silabas_por_segundo": 3.3` y `"uso_max": 0.85` en `voz.json`, y
   `--guion` avisa cualquier frase que ocupe más del 85 % de su escena (deja
   0,3 s libres o más). Si se mide la voz
   clonada del cliente (un párrafo de unas 100 sílabas a speed 1,0), se usa
   el 90 % de su ritmo. Detalle y fuentes: `docs/vendito/investigacion/elevenlabs.md`.
6. **En inglés** se pone `"idioma": "en"` en `voz.json` (cuenta sílabas en
   inglés). Los números van escritos como se dicen («ninety-nine dollars»).

## ElevenLabs: por escenas y con emociones, siempre

Regla de Junior del 2 de diciembre de 2026: «no puedes hacer el audio todo de
golpe porque suena robótico, haz el audio con emociones y por escenas, así
debería ser siempre. Que cada escena entregue el mensaje».

1. **Un clip por escena**, cada uno con su propia generación. Nunca el guion
   entero en una sola llamada.
2. **Cada clip lleva la emoción de su escena** con las etiquetas de
   `eleven_v4` entre corchetes, una o dos por clip, donde cambia el tono:
   `[proud] Everyone knows Latinos work hard, [determined] and we always go
   for the best result.` Etiquetas que funcionaron con «Junior English»:
   `[proud]`, `[determined]`, `[thoughtful]`, `[warmly]`, `[curious]`,
   `[confident]`, `[knowingly]`, `[inspired]`, `[calm]`, `[excited]`,
   `[sincere]`, `[reassuring]`, `[optimistic]`, `[friendly]`, `[heartfelt]`.
   Las etiquetas no se leen en voz alta. Antes de escribirlas, lee la guía
   del modelo (`creative_get_model_guide`).
3. **Dos tomas por clip** (en la misma llamada), en un mismo flujo de
   ElevenLabs. Una llamada no se repite para «reintentar»: cobra otra vez.
4. **Se elige la toma, no se adivina:**
   - Whisper (`hyperframes transcribe`) comprueba que diga bien el texto. En
     Behind 3D una toma sonaba a «Rebuild strategies» y se descartó.
   - Se mide el habla real de cada toma (silencedetect). Gana la que cabe en
     su escena; si las dos caben, la que respeta las comas y las pausas.
   - Si no cabe, primero se corre el clip unas décimas o se acorta una pausa
     larga dentro del silencio. No se acelera la voz.
5. **El volumen se empareja a medias** (60 % del camino a −24 LUFS): la
   escena tranquila sigue más suave que la orgullosa, pero ninguna se pierde
   bajo la música.
6. **Lo que se ve va con la palabra:** después de elegir las tomas, se sacan
   los tiempos de cada palabra y se corren los momentos de la escena (un
   chip, una palomita, una insignia) para que caigan en su palabra. Los
   subtítulos también se cortan por palabra, no por sílabas: con emociones
   hay pausas que el reparto por sílabas no adivina.

El ejemplo completo está en `scripts/video/judo-behind-3d-en/` (`voz-v4.py`
elige y prepara las tomas; `subtitulos.py --transcribir` saca los tiempos).

### La voz que quedó «genial» en español (Marketter v2, 3 dic 2026)

Junior: «este audio quedó genial, los visuales también, aprende lo que
hiciste». La versión 1 sonaba robotizada en partes; esto la arregló:

1. **eleven_v4 con la voz «Junior v2»**, idioma `es`, y **una sola etiqueta
   `[calm]` al principio de cada clip** (es un video que explica). Donde
   cambia de idea dentro de la escena, `[pause]`.
2. **Sin dos puntos en lo que lee la voz.** Los «:» cortaban la frase y la
   voz sonaba robotizada: se cambian por punto. Las listas van con comas.
3. **Los números escritos como se dicen** («ciento cincuenta por ciento»,
   «TP uno»). El subtítulo puede decir «TP1»; el guion de voz, no.
4. **No se corta ni se pega nada.** En la v1 se alargaban pausas pegando
   silencio y eso sonaba raro. eleven_v4 ya deja de 0,5 a 0,9 s entre
   frases: el dibujo se acomoda a la voz, no al revés.
5. **Los tiempos de cada palabra salen de ElevenLabs**, no de Whisper: el
   resultado de `creative_get_flow_run_status` trae `words` con el texto
   igual al guion (números en letras). Se guardan al bajar la toma
   (`NN-x.palabras.json`), porque los enlaces vencen en unas 2 horas.
   Whisper queda solo para revisar que la toma diga bien el texto.
6. **El video empieza en la presentación** (logo y título, 2,6 s sin voz) y
   la voz entra en la primera escena que explica.

Ejemplo armado: `scripts/video/marketter-como-funciona/` (`voz-escenas.json`,
`voz-elevenlabs.json`, `tiempos.py`).

## El tono

Tres registros, y el guion marca cuál va en cada línea:

1. **Energía**: el gancho, los pasos, el precio. De pie, sonriendo.
2. **Secreto**: los bucles abiertos. Más lento y más bajo, casi al oído. Es lo
   que hace que la gente se quede.
3. **Cercano**: el cierre. Como si le escribieras a un amigo.

- **De dueño a dueño, no de locutor de radio.** Seguro, cercano, sin gritar
  ni vender a la fuerza.
- **En un video que explica (para quien ya preguntó):** de asesor que explica
  con una pizarra; más pausado; las dudas ("¿y mi dinero?") en voz baja.
- **Las palabras que se marcan** van en una lista corta al final del guion.

## Cómo grabar (va en el guion)

1. **Un cuarto chico** con ropa o cortinas, sin eco; un clóset funciona.
2. **El teléfono a un palmo de la boca**, un poco de lado, para que la "p" y la
   "t" no golpeen.
3. **De pie**, si puede.
4. **Tres tomas seguidas del guion entero**, sin parar si se equivoca.

## Poner la voz en el video

**Si la voz viene de ElevenLabs (o de cualquier lector) en bloques:**

```bash
python3 calzar-voz.py voz.json bloque-1.mp3 bloque-2.mp3 …
```

- Corta cada bloque en sus frases por los silencios, eligiendo los que dejan
  frases del largo esperado: así una coma o unos «...» no se confunden con
  el final de una frase.
- Pone cada frase en el segundo de su escena. Si no cabe, la acelera hasta un
  10 % (más se nota). Si aun así se pasa, la siguiente entra un poco después en vez de
  pisarla, y lo avisa.
- Al final llama a `voz.py`, que baja los efectos mientras habla.

**Si el cliente arma la voz en CapCut:** cada clip va en el segundo que dice
el guion, sin el silencio del principio. Si uno se pasa, se acelera hasta un
5 % (no se nota) o un 10 % como máximo; si hace falta más, se regenera o se
acorta la frase.

**Si la voz es grabada de una sola toma:**

```bash
python3 voz.py salida/video.mp4 voz.m4a --desfase 0.2 --efectos -9
```

- `--desfase` corre la voz en segundos; negativo la adelanta. Se ajusta
  escuchando el gancho y el primer corte.
- `voz.py` hace cuatro cosas:
  1. limpia los graves de la voz;
  2. la comprime suave y la deja a −16 LUFS (el volumen de Reels y TikTok);
  3. baja los efectos mientras la voz habla;
  4. saca `salida/<video>-con-voz.mp4`.
- **Escúchalo entero antes de entregar.** Que ninguna frase pise el sonido
  clave de una escena (la caja registradora, el sello).
