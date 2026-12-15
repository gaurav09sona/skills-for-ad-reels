---
name: shader-film
description: >-
  Builds a short real-time film (about 20–60 s) on any topic as a single HTML
  file: WebGL2 fragment shaders for every image, noise-dissolve transitions,
  HTML captions and procedural WebAudio sound, no libraries and no image or
  audio files. Comes with a ready scaffold and a Playwright script that renders
  frozen frames for checking. Use when someone wants a "film", "video", "clip",
  "animated intro", "title sequence", "motion piece", "shader animation" or a
  cinematic explainer on a topic and does not insist on a real video file.
  German triggers: "Film zu", "Video zu", "Clip", "Intro", "animiertes Intro",
  "filmische Präsentation", "Shader-Film", "Shader-Animation". Not for editing,
  cutting, summarising or transcribing existing video, slide decks, GIF or
  Lottie animations, data dashboards, or full 3D scenes with three.js.
---

# Shader-Film

Baue zu einem Thema einen kurzen, filmischen Clip, der im Browser in Echtzeit
gerendert wird: eine einzige HTML-Datei, reines WebGL2, keine Bibliotheken,
keine Bild-, Schrift- oder Audiodateien. Alles (Bilder, Licht, Übergänge, Ton)
ist Mathematik.

Zum Skill gehören zwei Dateien. Ihre Pfade sind relativ zum Ordner dieses
Skills, nicht zum Projekt des Nutzers. Im Folgenden steht `<skill>` für diesen
Ordner.

- `<skill>/assets/film.html`: das Gerüst. Kopieren, nicht abtippen.
- `<skill>/scripts/shot.py`: rendert eingefrorene Einzelbilder und meldet
  Shader- und Laufzeitfehler.

## Ablauf

1. **Dramaturgie zuerst (kein Code).** Lege fest:
   - 3 bis 5 Szenen zu je 6 bis 12 s, Standard 3 Szenen und 30 s.
   - Pro Szene EIN starkes Bildmotiv aus der Welt des Themas (eine Kurve, ein
     Ring, Strahlen, ein Feld aus Lichtern, eine Welle), dazu eine Headline von
     höchstens 6 Wörtern und optional eine Unterzeile.
   - Ein durchgehendes Motiv oder eine Pointe, die am Ende wiederkehrt
     (Callback). Das trägt den Film mehr als jeder Effekt.
   - Farbwelt: dunkler Grund, ein warmes Hauptlicht, höchstens eine kalte
     Kontrastfarbe.
   - Fakten im Text müssen stimmen. Schematische Darstellungen als
     „schematisch“ kennzeichnen.
   - Sprache von Texten, Buttons und `lang` folgt der Sprache des Nutzers.
2. **Bauen.** `<skill>/assets/film.html` an den Zielort kopieren (Name zum Thema,
   sonst `film.html` im aktuellen Ordner) und dort ändern:
   - Zeiten nur in `START`, `DUR` und `TR` im Script. Shader-Uniforms und
     Glocken lesen sie von dort.
   - Jede Szene ist `vec3 sceneN(vec2 p,float t)`. `t` zählt ab dem ersten
     sichtbaren Pixel der Szene, also ab Beginn des einlaufenden Dissolve,
     und ist nie negativ.
   - Je Szene ein Textblock `.t` mit `data-in`/`data-out` in absoluten
     Sekunden. Faustregel: `data-in` ≥ Szenenstart + `TR` + 0,3,
     `data-out` ≤ nächster Szenenstart − `TR` − 0,1.
   - Die Beispielszene `scene0` und ihr Label zeigen Linie, Ring, Lichtpunkt
     und ein Label an einem Shader-Punkt. Ersetzen, nicht stehen lassen.
3. **Prüfen** mit `<skill>/scripts/shot.py` (Pflicht, siehe unten). Korrigieren und
   neu prüfen, bis ein vollständiger Durchgang nach der letzten Änderung ohne
   Befund ist.
4. **Ausliefern:** Pfad nennen, Szenen in zwei, drei Sätzen beschreiben, sagen,
   was geprüft ist. Nicht den Code ins Chatfenster kippen.

## Techniken, die funktionieren

Die Helfer `PI`, `TAU`, `px` (ein Pixel im p-Raum), `sdSeg` und `glow` stehen
im Gerüst.

- **Leuchtende Linien über Distanzfelder:** `c+=glow(d,w,col)`, also Kern
  `1.-smoothstep(w-px*.5,w+px,d)` plus enger Glow `exp(-d*70.)` plus weiter
  Glow `exp(-d*14.)`. `smoothstep` nie mit vertauschten Kanten aufrufen, das
  ist in GLSL undefiniert.
- **Glow nie mit `step()` maskieren.** Sonst entstehen sichtbare Rechtecke und
  Tortenstücke. Stattdessen die Distanz zum *gezeichneten Abschnitt* nehmen:
  den Parameter clampen (`q=clamp(a,0.,len)`, `d=length(v-dir*q)`), bei Bögen
  außerhalb des Winkels die Distanz zu den Endpunkten.
- **Kurven y=f(x):** `d=abs(p.y-f(x))/sqrt(1.+f'(x)*f'(x))`, Ableitung
  numerisch. Das ist eine Näherung erster Ordnung, sie wird bei starker
  Krümmung dünner.
- **Lichtpunkte:** `k/(d*d+e)`, bei vielen Punkten zusätzlich `*exp(-d*30.)`,
  damit sich keine Sektoren aufsummieren.
- **Bewegte Partikel mit Schweif** im Polarraum: Winkeldifferenz
  `da=mod(pa-th+PI,TAU)-PI`. Die Intensität hinter dem Schweifende auf 0
  auslaufen lassen, sonst entstehen harte Speichen. Vorsicht an der Naht von
  `atan`.
- **Logarithmischer Zoom** (Maßstäbe von Metern bis Lichtjahren): mehrere
  Sternfeld-Ebenen, je Ebene `ph=mod(z+float(k),4.)`, Maßstab `exp(ph)`,
  Gewicht `sin(PI*ph/4.)`, damit jede Ebene weich ein- und ausblendet.
- **Hintergrund:** fbm-Noise, sehr dunkel. Linear etwa 0.0002 bis 0.0013
  (im Gerüst), weil Tonemapping plus Gamma dunkle Werte stark anheben: schon
  0.004 erscheint als sichtbares Grau.
- **Übergänge:** Noise-Dissolve mit glühender Kante (im Gerüst). Weitere Ideen:
  radialer Wipe, Pixel-Kacheln, Zoom-Blur, Linien-Kollaps.
- **Finish (im Gerüst):** Tonemapping `1.-exp(-c*1.4)`, Gamma 2.2, Filmkorn,
  Vignette im Hintergrund, Ein- und Ausblenden.
- **Texte sind HTML über dem Canvas** (scharf, mit Blur-Rise-Animation).
  Labels an Shader-Punkten sitzen direkt unter `#stage` und werden jeden Frame
  per `toCss` aus derselben Formel gesetzt wie im Shader.
- **Ton (nur nach Klick):** WebAudio-Drone aus 2 bis 3 leicht verstimmten
  Sägezähnen, Tiefpass mit Filterfahrt über die Szenen, synthetische Glocken
  aus Sinustönen im Verhältnis 1 : 2,76 : 5,4 (inharmonische Teiltöne wie bei
  einem Klangstab) mit exponentiellem Abklingen an den Szenenwechseln.
- **Schlusseffekt per CSS** auf `#stage` (Klasse `end`, im Gerüst) ist billig
  und wirkt.
- **Schriften:** das Gerüst nutzt Systemschriften. Ein Webfont nur auf Wunsch
  des Nutzers. Google Fonts lädt von Googles Servern, auf einer
  veröffentlichten Seite ist das im deutschsprachigen Raum ein
  Datenschutzthema.
- **Compile-Fallen in GLSL ES 3.00:** reservierte Namen wie `sample`, `input`,
  `output`, `filter`, `half`, `active`, `common` nicht als Bezeichner, Floats
  immer mit Punkt (`1.` statt `1`).

## Prüfen (Pflicht)

Nie ungesehen ausliefern.

```
python <skill>/scripts/shot.py film.html            # Szenenmitten, Übergangsmitten, Schlussbild, 1280x720 und 390x844
python <skill>/scripts/shot.py film.html 9.8 21.3   # eigene Zeitpunkte
python <skill>/scripts/shot.py film.html --sound    # zusätzlich ein Lauf mit Ton (fängt Audiofehler)
```

Das Skript friert die Zeit über `window.__seek(t)` ein, rendert und schreibt
die Bilder in einen neuen Temp-Ordner, dessen Pfad es ausgibt (`--out` setzt
einen eigenen). Exit 1 heißt Console- oder Laufzeitfehler, der Info-Log steht
im Output. Ist Pillow installiert, misst es je Bild die Helligkeit der
hellsten 0,5 % ohne Texte und warnt unter 40: dann zeigt der Shader kein
Motiv. Am Anfang und am Ende des Films ist die Warnung richtig. Jedes Bild mit
dem Read-Tool ansehen, die Zahlen ersetzen das nicht.

Zeitfenster und Szenen liest das Skript aus `window.__film`. Wer `START`,
`DUR` oder `TR` umbenennt oder `__seek` entfernt, macht die Prüfung blind.

Fehlt Playwright, **vor der Installation den Nutzer fragen**
(`python -m pip install playwright`, `python -m playwright install chromium`).
Das Skript fällt auf ein installiertes Chrome zurück. Ist keine Prüfung
möglich, wird das bei der Auslieferung ausdrücklich gesagt.

Checkliste pro Bild:

- Kein Fehler im Output, Bild nicht schwarz.
- Keine Rechtecke, Tortenstücke oder harten Kanten im Glow.
- Hintergrund wirklich dunkel, nicht grau.
- Texte überlappen weder einander noch Labels oder das Hauptmotiv. Headlines
  brechen nicht wortweise um, auch nicht bei 390×844.
- Das Hauptmotiv ist im Hochformat nicht abgeschnitten.
- Die Übergangsmitte sieht gewollt aus.
- Das Schlussbild trägt die Pointe.

## Grenzen und Hinweise

- Läuft live im Browser, es entsteht keine mp4. Wer eine Videodatei will:
  `python <skill>/scripts/shot.py film.html --sequence 30` rendert alle Frames
  deterministisch in einer Größe (die erste `--size`, Default 1280×720), das
  Skript nennt danach den ffmpeg-Befehl. Texte springen
  dabei ohne ihre Einblend-Animation, der Ton fehlt und muss separat
  aufgenommen werden. Für eine Aufnahme mit allem: Bildschirmaufnahme.
- Ton startet nur nach Nutzerklick (Browser-Regel), deshalb das Start-Overlay.
- Shader-Kosten im Blick behalten: Schleifen über höchstens etwa 40 Elemente
  pro Pixel, sonst ruckelt es auf Laptops. Das Gerüst deckelt die Pixelzahl
  des Canvas.
- Für Größeres (echte 3D-Szenen, Schatten, Volumenwolken) dasselbe Prinzip mit
  mehreren Render-Passes ausbauen und den Prüfablauf beibehalten.
