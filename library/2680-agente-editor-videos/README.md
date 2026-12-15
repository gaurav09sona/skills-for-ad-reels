# 🎬 Agente editor de videos

Skill para **Claude Code** que edita tus videos hablándole en español. Le dices *"déjalo fluido"* y te quita los silencios, los tropiezos y los arranques en falso — sin tocar tu voz y sin que se desincronice el audio.

Pensada para quien graba mucho: clases, tutoriales, anuncios, reels.

---

## Qué hace

| | Qué resuelve |
|---|---|
✂️ **Cortar** | Quita silencios, muletillas y errores de un video largo |
🔗 **Unir** | Pega clips grabados por partes, sin glitch en las uniones |
🪶 **Optimizar** | Baja el peso del archivo sin que se note en calidad |
⚡ **Motion graphics** | Monta secciones con texto animado, b-roll y subtítulos |
🎓 **Live → Curso** | Convierte una clase en vivo en lecciones, quitando todo lo que delata el directo |

---

## Instalación

### ⚡ La forma fácil: que Claude Code lo haga por ti

Abre Claude Code y pega el prompt de **[INSTALAR-CON-CLAUDE.md](INSTALAR-CON-CLAUDE.md)**.
Te revisa el sistema, instala lo que falte, descarga la skill, te guía con la API key
y hace una prueba real con un video tuyo. No necesitas saber nada técnico.

<details>
<summary><b>O hazlo a mano</b> (clic para desplegar)</summary>

### 1. Descarga la skill

```bash
git clone https://github.com/dantedelao89/skill-editor-videos.git ~/.claude/skills/agente-editor-videos
```

> El repo se llama `skill-editor-videos` pero la carpeta destino debe ser
> `agente-editor-videos` — por eso el comando lleva la ruta al final. Cópialo tal cual.

Reinicia Claude Code. Escribe `/agente-editor-videos` y debe aparecer.

**Para actualizar** cuando haya mejoras:
```bash
cd ~/.claude/skills/agente-editor-videos && git pull
```

### 2. Instala lo que necesita

**ffmpeg** — es lo único imprescindible. Procesa todo el video y audio.

```bash
# Mac
brew install ffmpeg
```
> ¿No tienes Homebrew? Instálalo primero desde [brew.sh](https://brew.sh).
> Windows: descarga desde [ffmpeg.org](https://ffmpeg.org/download.html) y añádelo al PATH.

**Python** (viene en Mac) más tres librerías:
```bash
pip3 install requests numpy soundfile
```

**Node.js** — solo si vas a hacer motion graphics. [nodejs.org](https://nodejs.org)

Comprueba que todo está listo:
```bash
ffmpeg -version | head -1 && python3 -c "import requests, numpy, soundfile; print('✓ todo listo')"
```

</details>

### 3. Tu API key de ElevenLabs

La skill **transcribe tu audio palabra por palabra** para saber dónde cortar. Sin eso no puede distinguir un silencio de una pausa dramática.

1. Entra a [elevenlabs.io](https://elevenlabs.io) y crea tu cuenta
2. Ve a tu perfil → **API Keys** → crea una
3. En **la carpeta donde tengas tus videos**, crea un archivo `.env`:

```bash
ELEVENLABS_API_KEY=tu_key_aqui
```

```bash
chmod 600 .env      # que solo tú puedas leerlo
```

> ⚠️ El `.env` va en **tu proyecto**, no dentro de la skill. Y nunca lo subas a GitHub.

El plan gratuito de ElevenLabs alcanza para bastante. Transcribir una clase de 2 horas cuesta muy poco.

---

## Cómo se usa

Abre Claude Code en la carpeta de tus videos y **habla normal**. No hay comandos que memorizar.

### Para quitar silencios y errores

Estas frases activan el corte:

```
déjalo fluido mi_video.mp4
hazle los cortes
quítale los silencios
quita los silencios y los errores
déjalo fluido y quita las repeticiones
```

**Qué hace exactamente:**
- Quita los silencios entre frases
- Detecta y elimina arranques en falso (*"probemos con otro… probemos con otro ángulo"*)
- Quita tartamudeos (*"por lo, por lo que…"*)
- **Respeta las repeticiones que son énfasis** — si repites algo a propósito con una pausa, se queda
- No toca tu voz: ni filtros, ni denoise, ni nada que te cambie el timbre
- Deja el audio perfectamente sincronizado

**Si te queda muy apretado**, díselo:
```
quedó muy cortado, déjalo más suelto
```
Tiene tres niveles según el tipo de video: pantalla compartida (apretado), clase hablada (medio) y anuncio (suelto).

### Para unir clips

```
une estos videos
pégalos en este orden: intro, parte1, parte2
junta los clips de la carpeta grabaciones
```
Si los clips son iguales, los pega **sin recomprimir** — cero pérdida de calidad.

### Para bajar el peso

```
bájale el peso
optimízalo sin perder calidad
compríme lo para mandarlo por WhatsApp
```
Conserva resolución y fps. Te dice cuánto ahorró y verifica con métricas que no se degradó.

### Para convertir una clase en vivo en curso

```
conviértelo en curso
quítale todo lo que se vea que es en vivo
déjame solo la parte práctica
córtalo en lecciones
```
Encuentra y quita: saludos, despedidas, lectura del chat, nombres de asistentes, referencias al reloj (*"ya va media hora"*), pausas para ir por agua, menciones a la plataforma. Y corta el resultado en lecciones que **abren anunciando su tema**.

### Para motion graphics

```
hazlo dinámico
ponle subtítulos
móntale motion graphics a los primeros 30 segundos
```
Requiere Node.js. Usa [Remotion](https://remotion.dev) por debajo.

### Si no sabes por dónde empezar

```
/agente-editor-videos
```
Te muestra el menú con todo lo que puede hacer.

---

## Cómo trabaja (para que sepas qué esperar)

1. **Transcribe** tu video palabra por palabra, con tiempos exactos
2. **Analiza** dónde hay silencios, tropiezos y repeticiones
3. **Te muestra la lista** de lo que va a quitar, antes de tocar nada
4. **Corta y renderiza**
5. **Verifica el resultado**: vuelve a transcribir y compara que no se perdió ni una palabra

Ese paso 5 es el que importa. No te entrega nada sin comprobar que tu voz está completa.

---

## Personalizar

**Tu propio estilo visual.** Las referencias de motion graphics describen la identidad del autor (colores, tipografías). Si tienes la tuya, cambia los tokens en `references/estilo-bitacora.md` — los componentes de `templates/` funcionan con cualquier paleta.

**Tu biblioteca de recursos.** Algunas referencias asumen una carpeta local con b-roll, música y efectos. Si no la tienes, pasa tus archivos a mano: el resto del flujo es idéntico.

---

## Problemas frecuentes

**"No encuentra ffmpeg"** → No está instalado o no está en el PATH. Prueba `ffmpeg -version`.

**"Falla al transcribir"** → Revisa que el `.env` esté en la carpeta correcta (donde están tus videos, no dentro de la skill) y que la key sea válida.

**"El render tarda muchísimo"** → En videos de más de una hora es normal que tarde. La skill los procesa por bloques justo para evitarlo; si ves que va lentísimo, avísale y ajusta.

**"Se comió palabras"** → Dile *"quedó muy apretado"* y lo rehace con más margen.

---

## Qué NO incluye

- Ninguna API key — cada quien pone la suya
- La biblioteca de b-roll, música y efectos del autor
- Logos ni capturas de marca

## Licencia

Las tipografías de `fonts/` son de Google Fonts bajo **SIL Open Font License 1.1** (ver `fonts/LICENCIAS.md`).
El resto del contenido se comparte para uso libre dentro de la comunidad.
