#!/usr/bin/env python3
"""
detectar_vivo.py — encuentra TODO lo que delata que un video fue una clase en vivo.

Uso:
    python3 detectar_vivo.py <transcripcion.json> [--ya 0-36,669-715] [--json salida.json]

Por qué existe
--------------
Buscar delatores con una lista de palabras clave FALLA. En una clase real se
escaparon "Alumno B", "media horota", "dos horitas" y "hasta aquí chicos" — cuatro
pasadas de render desperdiciadas.

La detección de nombres es EXHAUSTIVA POR CONSTRUCCIÓN: no busca nombres conocidos,
busca toda palabra capitalizada a mitad de frase y descarta las marcas/herramientas.
Lo que sobra son nombres de personas. No se le escapa uno nuevo.

Salida: lista de candidatos con timestamp y contexto, agrupados por tipo y ordenados
por gravedad. NO decide por ti — tú lees el contexto y eliges.
"""
import argparse, json, re, sys, unicodedata

# ── palabras capitalizadas que NO son nombres de persona ────────────────────
MARCAS = {
    # herramientas / plataformas
    "CapCut","Canva","Envato","Pexels","Pixabay","Unsplash","Freepik","Magnific","Flaticon",
    "YouTube","Facebook","Instagram","TikTok","Google","Chrome","Safari","Zoom","Drive","Meet",
    "Classroom","Skool","WhatsApp","Telegram","Photoshop","Premiere","Illustrator","Figma",
    "ChatGPT","Claude","Gemini","Midjourney","Runway","Flow","NanoBanana","Veo","Sora","Kling",
    "Excel","Word","PowerPoint","Notion","Airtable","Shopify","Amazon","Shein","Temu","Netflix",
    "Windows","Mac","iPhone","Android","PNG","JPG","MP4","PDF","GIF","IA","AI","URL","DM","CTA",
    "Reels","Shorts","Stories","Wi","Fi","Bluetooth","USB","QR","HD","Full",
    # UI y términos de edición que suelen ir capitalizados
    "Transformación","Escala","Velocidad","Mezcla","Básico","Video","Audio","Texto","Efectos",
    "Transiciones","Transición","Transcripción","Subtítulos","Importar","Exportar","Proyecto",
    "Archivos","Bloquear","Copiar","Pegar","Generar","Dividir","Eliminar","Relación","Aspecto",
    "Compartir","Descargar","Inicio","Nuevo","Plantillas","Elements","Core","Pro","Plus","Shadow",
    "Ingredientes","Storyboard","Prompt","Keyframe","Keyframes",
    # muletillas e interjecciones que empiezan frase pero caen a media por puntuación rara
    "Ay","Dios","Ojo","Okey","Okay","Ok","Ah","Eh","Mmm","Mhm","Ajá","Ándale","Miren","Mira",
    "Entonces","Listo","Bueno","Perfecto","Aquí","Ahora","Ahí","Así","Pues","Digo","Vean",
    "Recuerden","Déjenme","Fíjense","Imagínense","Veamos","Vamos","Vas","Van","Voy","Va",
    "Hola","Adiós","Gracias","Excelente","Súper","Claro","Sí","No","Nos","Les","Le","Me","Te",
    "Si","Y","O","A","El","La","Los","Las","Un","Una","Para","Por","Con","De","En","Que","Se",
    "Lo","Es","Su","Mi","Al","Del","Como","Cuando","Pero","Más","Muy","Ya","También","Todo",
    "Toda","Esto","Esta","Este","Ese","Esa","Eso","Nada","Solo","Solamente","Cada","Otro","Otra",
    "Hay","Ver","Hacer","Dice","Dicen","Tal","Vez","Bien","Mal","Primero","Segundo","Tercero",
    "Número","Uno","Dos","Tres","Cuatro","Cinco","Seis","Siete","Ocho","Nueve","Diez","Cero",
    "Internet","Stock","Nombres","Qué","Cómo","Dónde","Cuándo","Quién","Cuánto","Oye",
}

# ── patrones de meta-discurso, por gravedad ─────────────────────────────────
PATRONES = [
    ("reloj de la sesión", 3, r"(ya va(mos)? (media|una|casi) hora|son dos horit|media horot|"
        r"(diez|quince|veinte|treinta|cinco) minutos tarde|nos quedan pocos minutos|"
        r"me llev[ée] otra|se me (fue|pas[óo]) el tiempo|llevamos (ya )?(una|dos|media)|"
        r"ni siquiera hemos empezado|voy a apurarme|me estoy alargando)"),
    ("pausa física", 3, r"(denme un minut|denme una (ligera )?pausa|ahorita (vuelvo|regreso)|"
        r"ya (volv[íi]|regres[ée])|voy corriendo por|permítanme un|ahí les va un momento|"
        r"voy por (mi|el|un)|dame un segundo|espérenme tantito)"),
    ("plataforma / dónde verlo", 3, r"(classroom|clases grabadas|la grabaci[óo]n (queda|estar[áa]|la suben)|"
        r"lo pueden volver a ver|d[óo]nde (puedo |se )?(vuelvo a )?ver esta clase|"
        r"enlace de zoom|link de la sesi[óo]n|en la comunidad lo suben)"),
    ("interpelación al público", 3, r"(¿?alguna (duda|pregunta)\?|¿?tienen (alguna )?(duda|pregunta)|"
        r"pongan(me)? una manita|levanten la mano|ponme un uno|pongan un uno|"
        r"¿?me escuchan|¿?se escucha|¿?se ve bien la pantalla|¿?todo bien(,| por)? (ah[íi]|chicos)|"
        r"escr[íi]banme en el chat|com[ée]ntenme|d[íi]ganme (si|en el chat)|"
        r"no (se )?(me )?(vayan a )?perder|no me quiero ir tan r[áa]pido)"),
    ("lectura de chat", 3, r"(dice (el chat|aqu[íi]|por ac[áa])|en el chat (dice|pusieron|preguntan)|"
        r"me (preguntan|escriben|comentan) (aqu[íi]|en el chat)|"
        r"(alguien|aqu[íi]) (puso|escribi[óo]|mand[óo]) (un |el )?(link|enlace|mensaje)|"
        r"lo que puso|nos mand[óo] un)"),
    ("saludo / despedida", 2, r"(bienvenid[oa]s a (este|esta|la) (nuevo |nueva )?(live|clase|sesi[óo]n|taller)|"
        r"nos vemos (en|la) (la )?(siguiente|pr[óo]xima) (clase|semana|sesi[óo]n)|"
        r"feliz (noche|tarde|d[íi]a) a todos|gracias por (acompañarme|estar aqu[íi])|"
        r"¿?qu[ée] les pareci[óo].{0,20}(chicos|clase)|hasta aqu[íi],? (chicos|chicas))"),
    ("promesa de seguimiento", 2, r"(se los (paso|posteo|public|comparto) (despu[ée]s|luego|ahorita|al rato)|"
        r"lo subo (despu[ée]s|luego|al grupo)|si se me pasa public|"
        r"m[áa]ndenme (un )?mensaj|rec[uu][ée]rdenme|les publico)"),
    ("otra sesión", 1, r"(la (clase|sesi[óo]n) pasada|en la (siguiente|pr[óo]xima) clase|"
        r"la semana (pasada|que viene)|el (pr[óo]ximo|otro) (jueves|martes|lunes|mi[ée]rcoles|viernes)|"
        r"les doy una clasecita)"),
]

def nm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

def hm(t: float) -> str:
    t = float(t)
    if t >= 3600:
        return f"{int(t//3600)}:{int((t%3600)//60):02d}:{int(t%60):02d}"
    return f"{int(t//60):3d}:{t%60:05.2f}"

def main():
    ap = argparse.ArgumentParser(description="Detecta marcas de clase en vivo en una transcripción")
    ap.add_argument("transcripcion")
    ap.add_argument("--ya", default="", help="spans ya cortados, ej: 0-36,669-715 (segundos)")
    ap.add_argument("--json", help="volcar candidatos a JSON")
    ap.add_argument("--ctx", type=int, default=14, help="palabras de contexto (default 14)")
    a = ap.parse_args()

    d = json.load(open(a.transcripcion))
    W = [x for x in d["words"] if x.get("type") == "word"]
    if not W:
        sys.exit("La transcripción no tiene palabras.")

    ya = []
    for sp in filter(None, a.ya.split(",")):
        lo, hi = sp.split("-")
        ya.append((float(lo), float(hi)))
    cubierto = lambda t: any(lo - 2 <= t <= hi + 2 for lo, hi in ya)

    # frases con timestamp, para los patrones
    frases, cur, ini = [], [], None
    for x in W:
        if ini is None:
            ini = float(x["start"])
        cur.append(x["text"])
        if re.search(r"[.?!]$", x["text"]):
            frases.append((ini, " ".join(cur)))
            cur, ini = [], None
    if cur:
        frases.append((ini, " ".join(cur)))

    hallazgos = []

    # ── 1. NOMBRES PROPIOS (exhaustivo: mayúscula a mitad de frase) ──
    vistos = {}
    for i, x in enumerate(W):
        t = x["text"].strip(".,¿?¡!:;«»\"'()")
        if len(t) < 3 or not t[:1].isupper() or t in MARCAS:
            continue
        if not re.match(r"^[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+$", t):
            continue
        prev = W[i - 1]["text"] if i else "."
        if re.search(r"[.?!]$", prev):          # inicio de frase → no cuenta
            continue
        # inicio de cita o de corte de palabra: «Dice: "Podemos…"» / «hasta- Hasta aquí»
        if re.search(r"[:\-–«\"']$", prev):
            continue
        # va seguida de palabra en minúscula que la convierte en UI: "en Orientación es"
        nxt = W[i + 1]["text"] if i + 1 < len(W) else ""
        if re.match(r"^(es|era|est[áa]|tiene|dice)$", nm(nxt)):
            continue
        s = float(x["start"])
        if cubierto(s):
            continue
        vistos.setdefault(t, []).append(i)
    for nombre, idxs in vistos.items():
        for i in idxs:
            s = float(W[i]["start"])
            ctx = " ".join(w["text"] for w in W[max(0, i - a.ctx):i + a.ctx + 4])
            hallazgos.append({"tipo": "NOMBRE PROPIO", "grav": 3, "t": s,
                              "clave": nombre, "ctx": ctx})

    # ── 2. PATRONES de meta-discurso ──
    for etiqueta, grav, pat in PATRONES:
        rx = re.compile(pat, re.I)
        for t, f in frases:
            if cubierto(t):
                continue
            m = rx.search(nm(f))
            if m:
                hallazgos.append({"tipo": etiqueta.upper(), "grav": grav, "t": t,
                                  "clave": m.group(0)[:38], "ctx": f})

    # dedup por (tipo, segundo redondeado)
    seen, out = set(), []
    for h in sorted(hallazgos, key=lambda h: h["t"]):
        k = (h["tipo"], round(h["t"], 1))
        if k in seen:
            continue
        seen.add(k)
        out.append(h)

    # ── informe ──
    GRAV = {3: "ALTA ", 2: "MEDIA", 1: "BAJA "}
    print(f"\n{'═'*104}")
    print(f"DELATORES DE CLASE EN VIVO — {len(out)} candidatos"
          + (f"  (excluyendo {len(ya)} spans ya cortados)" if ya else ""))
    print(f"{'═'*104}")
    porgrupo = {}
    for h in out:
        porgrupo.setdefault(h["tipo"], []).append(h)
    for tipo in sorted(porgrupo, key=lambda k: (-porgrupo[k][0]["grav"], k)):
        hs = porgrupo[tipo]
        print(f"\n▸ {tipo}  [{GRAV[hs[0]['grav']]}]  ·  {len(hs)} casos")
        for h in hs:
            print(f"   [{hm(h['t'])}] «{h['clave']}»")
            print(f"              …{h['ctx'][:150]}…")

    print(f"\n{'═'*104}")
    print("SIGUIENTE PASO — no cortes con estos tiempos todavía:")
    print("  1. Lee el contexto de cada uno y decide: ¿se va, se queda, o se corta en parte?")
    print("  2. Los que enseñan algo (preguntas con respuesta útil) SE QUEDAN sin el «dice:».")
    print("  3. Localiza cada corte sobre el AUDIO REAL del archivo que vas a cortar,")
    print("     no sobre estos timestamps si vienen de otra versión del video.")
    print("  4. Revisa la costura de cada corte (qué se oye antes y después).")
    print(f"{'═'*104}\n")

    if a.json:
        json.dump(out, open(a.json, "w"), ensure_ascii=False, indent=1)
        print(f"→ {a.json}")

    sys.exit(1 if out else 0)

if __name__ == "__main__":
    main()
