# -*- coding: utf-8 -*-
"""Demo deck: nine screens that exercise most of the kit. Build with any theme:

    python scripts/build_deck.py examples/demo --theme slate

Content is a fictional first session of a twelve-week programme. Copy any screen as a starting point.
"""
from deckkit.kit import *

S = []

# 1 · cover: a strip of twelve blocks with today lit, three numbered lines, one cue
S.append(slide("Cover", ":00",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + eyebrow("THE PROGRAMME · SESSION 1 · WEEK 1 OF 12")
    + "<h2>Session one. Name the work.</h2>"
    + svg("0 0 1100 80", strip(12, {0: HIGHLIGHT}, labels={0: "today", 11: "Demo Day"}), "Twelve weeks, week one lit", top="0")
    + path("Two hours with a break at the hour, a lecture in the middle, and two short exercises.",
           "By the end you will have named one piece of your own work, and an assistant will have interviewed you about it.",
           "That interview is what next week is built from.", start=2)
    + cue("Cameras on if you can. Have the assistant signed in by the end of the lecture.", 5),
    "SATURDAY 9AM · TECHNICAL  /  SATURDAY 11AM · BUSINESS",
    notes("Welcome. Two hours today, with a break at the hour. For ten minutes I will explain what this programme is, then a lecture, then two exercises.",
          "Leave this up for two minutes past the hour while people join. Say the length and the break time.",
          "The chat filling with hellos.",
          "",
          "Three things I want you to leave with.")))

# 2 · three statements as panels with glyphs
S.append(slide("Three things", ":00–:03",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + "<h2>Three things to leave with today.</h2>"
    + panels(("eye", "A plain picture", "of what a model does with what you give it.", HIGHLIGHT),
             ("blocks", "The shape of the twelve weeks", "so you know where today sits and what you will show at the end.", COOL),
             ("card", "One piece of your own work", "named and written as steps. Next week is built from it.", WARM))
    + cue("Nothing today asks you to build anything. It asks you to describe something you already do.", 3),
    "A PICTURE · A SHAPE · ONE PIECE OF WORK",
    notes("Three things. A plain picture of what a model does with what you give it. The shape of the twelve weeks. And one piece of your own work, written down as steps.",
          "Point at each panel as it appears. Do not expand them; the lecture does that.",
          "", "", "Here is how the two hours run.")))

# 3 · the run of show as a bar that grows in
SEGS = [(10, "Intro", "the speaker", INK, CARD), (8, "Coaches", "coaches", WARM, CARD), (15, "Meet", "rooms of 3", COOL, CARD),
        (25, "Lecture", "the speaker", INK, CARD), (5, "Break", "", NEUTRAL, INK), (17, "Interview", "solo", HIGHLIGHT_BG, INK),
        (15, "Pairs", "rooms of 2", COOL, CARD), (12, "Platform", "share screen", HIGHLIGHT, INK), (13, "Close", "the speaker", INK, CARD)]
S.append(slide("The two hours", ":03–:05",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + "<h2>How the two hours run.</h2>"
    + svg("0 0 1100 300", timeline_bar(SEGS) + legend([(INK, "speaker on slides"), (HIGHLIGHT, "share screen"), (COOL, "breakout rooms"),
                                                        (HIGHLIGHT_BG, "you, alone"), (WARM, "coaches"), (NEUTRAL, "break")], y=236, at=5)
          + txt(20, 290, "The strip at the top of every screen says which of these we are in, and who has the screen.", 21, INK, DISPLAY, weight="700", extra=anim(5.5)),
          "The two hours as a bar coloured by mode"),
    "INTRO · COACHES · MEET · LECTURE · BREAK · INTERVIEW · PAIRS · PLATFORM · CLOSE",
    notes("Ten minutes from me, eight from the coaches, fifteen in rooms of three. Then the lecture, a break, seventeen minutes with the assistant, fifteen in pairs, the platform, and the close.",
          "Walk the bar left to right with the cursor as it fills.", "", "", "Today is week one of twelve.")))

# 4 · a mechanism diagram: three boxes appear, then the arrows draw
def three_parts():
    o = [box(20, 40, 320, 300, WARM_BG, WARM, 2, extra=anim(0)),
         txt(44, 78, "1 · INSTRUCTIONS", 13, MUTED, MONO, ls="1.4", extra=anim(0)),
         txt(44, 128, "Written down.", 21, INK, DISPLAY, weight="700", extra=anim(0)),
         tlines(44, 160, "They do not change between one run and the next. They are still there when the run has finished.", 30, 17, MUTED),
         box(390, 40, 300, 300, COOL_BG, COOL, 2, extra=anim(1)),
         txt(414, 78, "2 · SOMETHING THAT RUNS THEM", 13, MUTED, MONO, ls="1.4", extra=anim(1)),
         txt(414, 128, "Reads the instructions.", 21, INK, DISPLAY, weight="700", extra=anim(1)),
         tlines(414, 160, "Does what they say. A loom. A room of clerks. A processor. A model.", 28, 17, MUTED),
         box(740, 40, 340, 300, HIGHLIGHT_BG, HIGHLIGHT, 2, extra=anim(2)),
         txt(764, 78, "3 · STATE", 13, MUTED, MONO, ls="1.4", extra=anim(2)),
         txt(764, 128, "What it reads and changes.", 21, INK, DISPLAY, weight="700", extra=anim(2)),
         tlines(764, 160, "The thing being worked on. Cloth. A ledger. Memory. Files in folders.", 32, 17, MUTED),
         arrow(352, 175, 378, 175, WARM, at=3),
         arrow(728, 160, 702, 160, COOL, at=4), txt(715, 138, "reads", 13, MUTED, DISPLAY, anchor="middle", extra=anim(4.5)),
         arrow(702, 200, 728, 200, COOL, at=5), txt(715, 232, "writes", 13, MUTED, DISPLAY, anchor="middle", extra=anim(5.5)),
         txt(20, 400, "Three parts, in every program that has been written.", 22, INK, DISPLAY, weight="700", extra=anim(6))]
    return svg("0 0 1100 420", "".join(o), "The three parts of any program")

S.append(slide("Three parts", ":36–:38",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + "<h2>A program has three parts.</h2>" + three_parts()
    + cue("Nothing in that description requires a computer.", 6),
    "INSTRUCTIONS · SOMETHING THAT RUNS THEM · STATE",
    notes("Set computers aside for a moment. A program is three things: instructions written down somewhere that does not change between runs; something that reads them and carries them out; and state, the thing being worked on.",
          "Go left to right, one box at a time, then the arrows.", "People working out where this leads. Give them the time.", "",
          "Now the same three boxes, with your own files in them.")))

# 5 · the cast: a person leaning to a rigid box, then a machine bending to the person
def bends():
    o = [box(20, 20, 520, 340, extra=anim(0)), txt(44, 54, "FOR TWO CENTURIES", 13, MUTED, MONO, ls="1.4", extra=anim(0)),
         f'<g{anim(0.5)}>' + figure(120, 250, HIGHLIGHT, lean=15) + "</g>",
         rigid(360, 150, 130, 90, WARM, extra=anim(0.5)),
         arrow(150, 190, 350, 190, WARM, at=1), txt(250, 176, "you learned its words", 14, MUTED, DISPLAY, anchor="middle", extra=anim(1.6)),
         txt(44, 320, "The person bent.", 21, INK, DISPLAY, weight="700", extra=anim(1.8)),
         box(560, 20, 520, 340, extra=anim(2)), txt(584, 54, "NOW", 13, MUTED, MONO, ls="1.4", extra=anim(2)),
         f'<g{anim(2.5)}>' + figure(660, 250, HIGHLIGHT) + "</g>",
         machine(880, 150, 150, 90, COOL, concave=22, extra=anim(2.5)),
         arrow(870, 190, 690, 190, HIGHLIGHT, at=3), txt(780, 176, "it reads yours", 14, MUTED, DISPLAY, anchor="middle", extra=anim(3.6)),
         txt(584, 320, "The machine bends.", 21, INK, DISPLAY, weight="700", extra=anim(3.8)),
         txt(20, 405, "It bends into whatever you have written down.", 22, INK, DISPLAY, weight="700", extra=anim(4.5))]
    return svg("0 0 1100 420", "".join(o), "For two centuries the person adjusted to the machine; now the machine adjusts to the person")

S.append(slide("Who bends", ":50–:51",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + "<h2>The direction of adjustment reversed.</h2>" + bends()
    + fnote("Gerald M. Weinberg, 1971: “Because the machines are rigid, the people who use them must, if they are to be successful, supply more than their share of flexibility.”", 5),
    "THE DIRECTION OF ADJUSTMENT",
    notes("For two hundred years the adjustment ran one way. You learned its words, its order, its fields. That reversed about three years ago. It reads your words, in your order.",
          "Point at the two arrows and let the reversal make the case.", "", "", "A story from the same book.")))

# 6 · a breakout screen
S.append(slide("Pairs", "1:20–1:35",
    mode("breakout", "BREAKOUT ROOMS · PAIRS · 15 MIN", "the host opens the rooms")
    + "<h2>Explain it. Your partner says it back.</h2>"
    + panels(("mic", "A talks for two minutes", "about their task, from the steps the assistant wrote back. B says nothing.", HIGHLIGHT),
             ("people", "B says it back", "and then names what was missing, or what they could not have done from the description.", SOFT),
             ("loop", "Swap", "the same again, the other way round.", COOL))
    + cue("Write down the missing thing your partner named. It is the first line of your workbook.", 3)
    + fnote("Nobody can do a job from a two-minute description, and that includes the model.", 4),
    "TWO MINUTES · SAY IT BACK · NAME THE GAP · SWAP",
    notes("Rooms of two. A explains for two minutes. B says it back and names what was missing. Then swap.",
          "Open the rooms at 1:20. Broadcast at 1:27: swap. Broadcast at 1:33: two minutes.", "Partners who say it all makes sense. That is a partner who has not tried to say it back.",
          "Odd number: a coach pairs with the spare person.", "Welcome back.")))

# 7 · a prompt with a copy button
PROMPT = ("Interview me about one piece of work I do every week. Ask one question at a time and wait for my answer. "
          "Cover where the information comes from, what I do with it, what comes out and who receives it, the judgment only I can make, "
          "and where it goes wrong. Do not suggest tools or fixes. After eight questions, write my workflow back to me as numbered steps "
          "and list every question I could not answer clearly.")
S.append(slide("Interview", "1:03–1:20",
    mode("solo", "SOLO · 17 MIN · COACHES IN THE CHAT", "assistant open")
    + "<h2>The assistant interviews you.</h2>"
    + chat(("PASTE THIS INTO A NEW CHAT", e(PROMPT)), cls="prompt")
    + copy_button("interview")
    + cue("Answer one question at a time, in your own words. The prize is the questions you cannot answer.", 2),
    "ONE QUESTION AT A TIME · YOUR OWN WORDS",
    notes("Paste this into a new chat. It asks one question at a time and writes your workflow back as steps.",
          "Share the prompt in the chat as well as on screen. The copy button puts it on the clipboard.", "People typing long answers. Long is fine.",
          "If it starts solving: reply only ask questions until I say stop.", "When it writes your steps back, keep three things.")))

# 8 · a hub with spokes that draw
def hub():
    sats = [(200, 100, "Zoom", "screen", "the live session"), (900, 100, "Discord", "chat", "your pod, your coach"),
            (200, 290, "Email", "mail", "reminders and recaps"), (900, 290, "Community", "people", "the wider group")]
    o = []
    for k, (x, y, n, g, t) in enumerate(sats):   # spokes first, so the centre disc sits on top of them
        o.append(f'<line x1="550" y1="195" x2="{x}" y2="{y}" stroke="{RULE}" stroke-width="2"{draw(1 + k)}/>')
    o += [f'<circle cx="550" cy="195" r="94" fill="{CARD}" stroke="{COOL}" stroke-width="4"{draw(0)}/>',
          f'<circle cx="550" cy="195" r="90" fill="{CARD}"/>',
          txt(550, 191, "The platform", 22, INK, DISPLAY, weight="700", anchor="middle", extra=anim(0.4)),
          chip(516, 205, "work", HIGHLIGHT, HIGHLIGHT_BG, 68, extra=anim(0.6))]
    for k, (x, y, n, g, t) in enumerate(sats):
        d = 1 + k
        o.append(f'<g{anim(d + 0.4)}><circle cx="{x}" cy="{y}" r="52" fill="{CARD}" stroke="{NEUTRAL}" stroke-width="2"/>'
                 + glyph_svg(g, x - 12, y - 30, 24, COOL) + txt(x, y + 22, n, 17, INK, DISPLAY, weight="700", anchor="middle")
                 + txt(x, y + (76 if y > 200 else -66), t, 13, MUTED, MONO, anchor="middle") + "</g>")
    o.append(txt(20, 405, "Work lives on the platform. Talk lives on Discord. Nothing important lives in a message only you can see.", 20, INK, DISPLAY, weight="700", extra=anim(5.5)))
    return svg("0 0 1100 415", "".join(o), "The platform at the centre with four tools around it")

S.append(slide("Five tools", "1:45–1:47",
    mode("slides", "ON SCREEN · SLIDES", "the speaker")
    + "<h2>Five tools, one rule.</h2>" + hub(),
    "WORK ON THE PLATFORM · TALK ON DISCORD",
    notes("Zoom is where we meet. Discord is your pod and your coach. The platform is where your work lives. Email is reminders. The community is the wider group.",
          "Thirty seconds per tool. Say the rule once.", "", "", "Here is what is due.")))

# 9 · close: the strip returns with the last block lit
S.append(slide("Close", "1:57–2:00",
    mode("slides", "QUESTIONS · 3 MIN", "the host reads the chat")
    + "<h2>Twelve weeks to Demo Day.</h2>"
    + svg("0 0 1100 80", strip(12, {0: HIGHLIGHT, 11: COOL}, labels={0: "today", 11: "Demo Day"}), "Twelve weeks, first and last lit", top="0")
    + path("Twelve weeks from now the thing you demo is the work you named today, written down well enough to run.",
           "Today's job was to name it. This week's job is to write it down.", start=2)
    + cue("Thank you for the two hours. The recording and this deck go out by email tonight.", 4),
    "RECORDING AND DECK BY EMAIL TONIGHT",
    notes("Twelve weeks from now the thing you demo is the work you named today. Today's job was to name it. This week's job is to write it down.",
          "The host reads questions from the chat. Take three, then close on time.", "", "", "")))
