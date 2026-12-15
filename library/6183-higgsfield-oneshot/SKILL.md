---
name: higgsfield-oneshot
description: Craft one-shot Higgsfield video prompts for character-driven short-form ads (Instagram Reels, TikTok, 9:16). Analyzes product and customer pain points, builds a 3-act emotional arc, and outputs a single comprehensive prompt with handheld camera direction, dialogue with pauses, multi-angle cuts, audio direction, and optional Reference Element UUID. Use when user wants to create a Higgsfield prompt for a testimonial, UGC-style ad, or emotional brand story.
---

# Higgsfield One-Shot Prompt

One prompt → one Higgsfield generation → one complete video with internal cuts, organic dialogue, and ambient audio. No editing required.

## Inputs to collect

| Input | Required | Notes |
|-------|----------|-------|
| Character | Yes | Age, nationality, physical description, clothing |
| Setting | Yes | Location, lighting, mood |
| Product/brand | Yes | What it is, who it's for, what problem it solves |
| Tone | Yes | epic / intimate / emotional / urban / aspirational |
| Reference Element UUID | No | For character consistency across generations |

## Workflow

### 1 — Product analysis
Answer these before writing:
- What is the single biggest customer pain point?
- What does the product make possible that wasn't before?
- What is the emotional before → after transformation?
- What is the "llamé a mi mamá" moment — the private human peak that stops the scroll?

### 2 — Build the 3-act arc (30 seconds)
- **Act 1 (0–8s):** The pain. Specific, honest, relatable.
- **Act 2 (8–20s):** Discovery. Product enters naturally.
- **Act 3 (20–30s):** Transformation. One line that lands emotionally — not a feature, not a price. A human moment.

### 3 — Write the dialogue
- First person, spoken naturally
- Mark pauses explicitly: `...` and `Pausa.`
- One moment where the voice slightly cracks or softens — the emotional peak
- End with a clear, confident product statement

### 4 — Assemble the prompt

```
[OPENING ACTION + CAMERA STYLE], [CHARACTER DESCRIPTION], [SETTING].
Él/Ella dice: "[DIALOGUE WITH EXPLICIT PAUSES]"
La cámara hace cada 2-3 segundos cortes a diferentes planos: [ANGLE LIST].
[CHARACTER MOVEMENT OPTIONS].
QUE TODO SE VEA SÚPER ORGÁNICO, SÚPER NATURAL, CON PAUSAS, QUE NO SE SIENTA FORZADO NI MAL EXPRESADO.
[LIGHTING + SKIN TEXTURE + AESTHETIC].
AUDIO [AMBIENTE TYPE] — [SFX] — NATURALÍSIMO CON PAUSAS [DRAMÁTICAS/REALES].
<<<REFERENCE_ELEMENT_UUID>>> (if available)

(NO TEXT, NO LOGOS, NO SUBTITLES, NO CRAZY TRANSITIONS)
```

See [REFERENCE.md](REFERENCE.md) for camera vocabulary, tone guide, and full examples.

## Grill Mode — Pre-Production Interview

Before writing any prompt, run a relentless one-question-at-a-time interview to pressure-test the creative brief. Each question exposes a weak assumption that would survive until the generation and waste credits.

**Trigger:** user says "grílame", "grill me", "hazme el grill", or "pre-producción" before the brief is locked.

**Rules:**
- One question at a time. Wait for the answer before continuing.
- Always give your recommended answer so the user can redirect, not start from zero.
- If a question can be answered from context already given, skip it.
- Stop when all 9 questions are resolved or the user says enough.

**The 9 questions (in order):**

1. **El personaje es real?**
   ¿Este personaje realmente existe en la vida de tu cliente objetivo, o lo inventaste para que sea simpático? Un personaje falso se nota en el primer segundo.
   *Recomendación:* el personaje debe tener un defecto o una historia de fracaso específica — no genérica.

2. **El dolor es suficientemente específico?**
   "No tenía plata" es genérico. "No pude pagar el segundo semestre y no le dije nada a mis papás" es específico. ¿Cuál es la versión específica del dolor aquí?
   *Recomendación:* incluir un detalle concreto — número, fecha, situación — que haga al espectador decir "eso me pasó a mí".

3. **El pico emocional es humano o es una feature disfrazada?**
   "Ahorraste 30 millones" es una feature. "Llamé a mi mamá" es humano. ¿Cuál es el momento privado que nadie más vería pero todos reconocen?
   *Recomendación:* el pico debe ocurrir entre personas, no entre el personaje y el producto.

4. **El producto puede cumplir lo que el ad promete?**
   ¿"El mismo conocimiento, la misma certificación" es 100% verdad? Si el espectador investiga y encuentra que no, el ad destruye confianza.
   *Recomendación:* verificar el claim más fuerte antes de escribirlo. Si hay duda, suavizarlo o especificarlo.

5. **El tono es el correcto para dónde está el cliente emocionalmente?**
   Un cliente que acaba de perder su trabajo no quiere épico — quiere honesto. Un cliente que ya decidió estudiar quiere confianza. ¿En qué momento del journey está tu audiencia?
   *Recomendación:* elegir el tono según el estado emocional del espectador, no el que se siente mejor para la marca.

6. **¿Los primeros 2 segundos detienen el scroll?**
   El hook no es la primera frase — es el primer frame. ¿Qué ve el espectador antes de que el personaje abra la boca?
   *Recomendación:* el opening visual debe generar una pregunta en la mente del espectador ("¿por qué está así?", "¿qué pasó?").

7. **¿El espectador va a creerle a este personaje?**
   ¿El personaje, el setting y la ropa son coherentes con la historia que va a contar? Un apartamento demasiado bonito para alguien que "no tenía plata" rompe la ilusión.
   *Recomendación:* el entorno debe reflejar el punto de partida del personaje, no su punto de llegada.

8. **¿El diálogo suena como algo que una persona real diría?**
   Lee el script en voz alta. ¿Hay alguna frase que solo diría un copywriter? Si sí, reescríbela.
   *Recomendación:* cada línea debe pasar el test: "¿yo diría esto en una conversación con un amigo?"

9. **¿El CTA es claro sin ser un anuncio?**
   El espectador no debe sentir que lo están vendiendo — debe sentir que lo están invitando. ¿El cierre del personaje es una invitación o un slogan?
   *Recomendación:* terminar con una afirmación personal del personaje, no con una tagline de marca.

## Generation

After the prompt is approved:
- Model: `seedance_2_0` (Pro plan) or `seedance_2_0_mini` (Basic)
- Aspect: `9:16`
- Duration: `10–15s`
- `generate_audio: true`

Use `higgsfield-generate` to submit via CLI, or the Higgsfield MCP tools directly.
