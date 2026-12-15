#!/usr/bin/env python3
"""Create a zero-asset NEXORA animation project with original characters, dialogue, motion and combat beats."""
from __future__ import annotations
import argparse, datetime, json, re, unicodedata
from pathlib import Path


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")[:42] or "nexora-project"


def has(pattern: str, text: str) -> bool:
    return bool(re.search(pattern, text, re.I))


DEFAULT_DIALOGUE_LANGUAGE = "id-ID"


def detect_dialogue_language(prompt: str) -> str:
    text = prompt.lower()
    patterns = [
        (r"japanese|bahasa jepang|日本語", "ja-JP"),
        (r"korean|bahasa korea|한국어", "ko-KR"),
        (r"arabic|bahasa arab|العربية", "ar-JO"),
        (r"spanish|bahasa spanyol|español", "es-ES"),
        (r"french|bahasa perancis|bahasa prancis|français", "fr-FR"),
        (r"english|bahasa inggris|in english", "en-US"),
        (r"indonesian|bahasa indonesia|indonesia", "id-ID"),
    ]
    for pattern, language in patterns:
        if re.search(pattern, text, re.I):
            return language
    return "id-ID"


def make_dialogue(did: str, cid: str, text: str, start: float, emotion: str, language=None) -> dict:
    language = language or DEFAULT_DIALOGUE_LANGUAGE
    return {"dialogueId": did, "characterId": cid, "text": text, "language": language,
            "emotion": emotion, "delivery": "natural cinematic dialogue", "startSeconds": round(start, 3)}


def phase_keys(start: float, duration: float) -> list[dict]:
    return [
        {"phase": "anticipation", "start": round(start, 3), "end": round(start + duration * .14, 3)},
        {"phase": "action", "start": round(start + duration * .14, 3), "end": round(start + duration * .72, 3)},
        {"phase": "follow-through", "start": round(start + duration * .72, 3), "end": round(start + duration * .88, 3)},
        {"phase": "recovery", "start": round(start + duration * .88, 3), "end": round(start + duration, 3)},
    ]


def make_character(cid: str, name: str, role: str, gender: str, palette: dict, personality: list[str], description: str) -> dict:
    female = gender == "female"
    return {
        "characterId": cid, "name": name, "role": role, "ageAppearance": "young adult",
        "genderPresentation": gender,
        "visualDescription": description,
        "wardrobe": f"Original layered anime costume, fitted silhouette, contrasting trim, gloves and boots; palette {palette['outfitColor']} with {palette['accentColor']} accents. Preserve exactly across shots.",
        "personality": personality,
        "movementTraits": "Expressive anime performance; readable anticipation, grounded weight transfer, head/gaze lead, torso counter-rotation, follow-through and secondary motion.",
        "appearance": {**palette, "height": 2.25 if not female else 2.16, "bodyType": "athletic", "facing": "toward-camera"},
        "modelPath": None,
        "motionAssets": {},
        "voice": {
            "voiceId": f"voice-{cid}", "engine": "auto",
            "description": "Use a language-matched local neural voice when installed. If the same model must serve multiple characters, distinguish delivery through pacing and acting cues; prefer separate authorized voice assets for distinct cast voices.",
            "languages": ["id-ID", "en-US"], "language": "id-ID", "delivery": "natural cinematic", "pitch": "mid-high" if female else "mid-low",
            "pace": 1.0 if female else .96, "genderPresentation": gender,
            "consent": "original"
        }
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--output-dir", default="projects")
    ap.add_argument("--aspect-ratio", choices=["9:16", "16:9", "1:1"], default="16:9")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--mode", choices=["auto", "zero-asset", "hybrid", "full-asset"], default="auto")
    ap.add_argument("--language", choices=["auto", "id-ID", "en-US", "ja-JP", "ko-KR", "ar-JO", "es-ES", "fr-FR"], default="auto")
    args = ap.parse_args()
    prompt = args.prompt.strip()
    global DEFAULT_DIALOGUE_LANGUAGE
    DEFAULT_DIALOGUE_LANGUAGE = detect_dialogue_language(prompt) if args.language == "auto" else args.language
    if len(prompt) < 12: raise SystemExit("Prompt terlalu singkat; jelaskan ide animasinya.")
    if not 12 <= args.fps <= 60: raise SystemExit("FPS harus antara 12 dan 60.")
    duration_match = re.search(r"(\d+)\s*(detik|seconds?|menit|minutes?)", prompt, re.I)
    duration = args.duration or ((int(duration_match.group(1))*60 if re.search(r"menit|minutes?", duration_match.group(2), re.I) else int(duration_match.group(1))) if duration_match else 45)
    if not 4 <= duration <= 900: raise SystemExit("Durasi harus antara 4 dan 900 detik.")

    lower = prompt.lower()
    fight = has(r"fight|battle|duel|combat|bertarung|pertarungan|perkelahian|berkelahi|pendekar|pedang|sword|martial.?arts|tendang|pukul", lower)
    portal = has(r"portal|gerbang|dimensi|isekai|dunia lain", lower)
    space = has(r"space|angkasa|orbit|planet|galaxy|antariksa", lower)
    scifi = has(r"sci.?fi|futur|cyber|robot|mecha|angkasa|space|neon|kota", lower)
    horror = has(r"horror|horor|seram|misteri|mystery|gelap", lower)
    desert = has(r"desert|gurun|padang pasir", lower)
    snow = has(r"snow|salju|es|ice|frozen", lower)
    dojo = has(r"dojo|samurai|ninja|jepang|japanese|kuil|temple", lower)
    underwater = has(r"underwater|bawah laut|samudra|ocean|laut dalam|kapal selam", lower)
    volcano = has(r"volcano|gunung berapi|vulkanik|lava|magma", lower)
    medieval = has(r"medieval|abad pertengahan|kastil|castle|knight|kerajaan klasik", lower)
    alien = has(r"alien|planet asing|exoplanet|extraterrestrial", lower)
    female_lead = has(r"karakter utama perempuan|tokoh utama perempuan|perempuan sebagai protagonis|female protagonist|heroine", lower)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M%S")
    project_id = f"{slug(prompt[:44])}-{stamp}"
    if args.aspect_ratio == "9:16": width, height = 1080, 1920
    elif args.aspect_ratio == "1:1": width, height = 1080, 1080
    else: width, height = 1920, 1080

    hero_id = "char-protagonist"
    hero_name = "Aira" if female_lead else "Raka"
    hero = make_character(hero_id, hero_name, "lead", "female" if female_lead else "male",
        {"skinColor":"#f0c5ad", "hairColor":"#171b2b", "outfitColor":"#17243d", "accentColor":"#42d8ff", "eyeColor":"#39d7fa", "hairStyle":"layered-spiky", "eyeStyle":"large-anime"},
        ["curious", "resilient", "determined"],
        "Original anime-inspired young adult protagonist with large expressive eyes, layered sculpted hair, readable silhouette and distinctive cinematic costume. Generated procedurally in the built-in 3D character factory.")
    characters = [hero]
    sword_fight = fight and has(r"pedang|sword|katana|blade|samurai|tebas", lower)
    if sword_fight:
        hero["weapon"] = {"type": "katana", "hand": "right", "material": "tempered-energy-steel"}
    opponent_id = None
    if fight:
        opponent_id = "char-rival"
        rival = make_character(opponent_id, "Kaito", "rival", "male" if female_lead else "female",
            {"skinColor":"#e8bca5", "hairColor":"#aebbd1", "outfitColor":"#321d36", "accentColor":"#ff526f", "eyeColor":"#ff8b83", "hairStyle":"long-layered", "eyeStyle":"large-anime"},
            ["proud", "skilled", "strategic"],
            "Original rival anime fighter with contrasting silver/lavender hair, sharp expressive eyes, dark layered combat costume and red energy accents; distinct silhouette from protagonist.")
        if sword_fight:
            rival["weapon"] = {"type": "katana", "hand": "right", "material": "crimson-energy-steel"}
        characters.append(rival)
    elif portal:
        opponent_id = "char-guardian"
        guardian = make_character(opponent_id, "Penjaga", "guardian", "female",
            {"skinColor":"#efd0c3", "hairColor":"#dceeff", "outfitColor":"#253c62", "accentColor":"#8feaff", "eyeColor":"#a4f6ff", "hairStyle":"long-flowing", "eyeStyle":"large-anime"},
            ["calm", "mysterious", "protective"],
            "Original mysterious anime guardian with long pale-blue hair, large luminous eyes, flowing layered cloak and cyan edge lighting.")
        characters.append(guardian)

    if fight:
        beat_specs = [
            ("Duel di Bawah Hujan", "Two fighters face each other, measure distance and raise their guard.", "guard", "guard"),
            ("Benturan Pertama", "Raka probes with a jab-cross combination; Kaito slips outside and counters.", "jab", "dodge"),
            ("Serangan Balik", "Kaito drives a hook; Raka catches it on the forearm and answers with an uppercut.", "uppercut", "hit_react"),
            ("Pertukaran Cepat", "Both fighters exchange a roundhouse, parry, sword-like energy slash and evasive step.", "roundhouse", "parry"),
            ("Finisher Sinematik", "Raka leaps into a decisive energy strike; Kaito blocks late, recoils and is pushed backward.", "jump_attack", "knockback"),
            ("Hening Setelah Benturan", "Dust and rain settle; both fighters recover, breathing hard, still facing each other.", "idle", "guard"),
        ]
        title = "NEXORA — Anime Duel: Zero-Asset Episode"
    elif portal:
        beat_specs = [
            ("Hutan Berkabut", f"{hero_name} walks through a foggy forest, scanning the path.", "walk", "idle"),
            ("Cahaya di Antara Pohon", f"{hero_name} stops and turns toward a distant blue light.", "turn", "idle"),
            ("Gerbang Terbuka", "An ancient portal blooms with cyan light; the guardian appears within it.", "reach", "wave"),
            ("Keraguan", f"{hero_name} looks back, breathes, then makes a firm decision.", "turn", "idle"),
            ("Melangkah Masuk", f"{hero_name} accelerates from a walk into a run and crosses the portal.", "run", "idle"),
            ("Dunia Aetheria", f"{hero_name} arrives in a floating kingdom and looks up in awe.", "idle", "idle"),
        ]
        title = "AETHER — The Gateway of Another World"
    else:
        beat_specs = [
            ("Opening", f"Introduce {hero_name} and establish the world, mood and immediate goal.", "walk", "idle"),
            ("Discovery", f"{hero_name} notices an unusual event and turns toward it.", "turn", "idle"),
            ("First Response", f"{hero_name} approaches carefully and reaches toward the central object.", "reach", "idle"),
            ("Complication", f"A new obstacle appears; {hero_name} reacts with concern and regains composure.", "dodge", "idle"),
            ("Climax", f"{hero_name} commits to the decisive action and moves through the challenge.", "run", "idle"),
            ("Resolution", f"{hero_name} settles into a new view of the world; end on a clear emotional beat.", "idle", "idle"),
        ]
        title = "NEXORA — Original Anime Short"

    ratios = [0.15,0.14,0.17,0.16,0.20,0.18]
    durations = [duration*x for x in ratios]; durations[-1] += duration-sum(durations)
    scenes=[]; motion_scenes=[]; cursor=0.0
    for i,(scene_title,purpose,hero_action,rival_action) in enumerate(beat_specs):
        d=durations[i]; start=cursor; end=start+d
        if fight:
            location = "rain-soaked neon training courtyard" if scifi else ("snow-covered mountain shrine" if snow else ("desert arena" if desert else "moonlit forest arena"))
        elif underwater: location="underwater coral city with drifting kelp and blue light shafts" if i<5 else "deep ocean trench with bioluminescent life"
        elif volcano: location="black volcanic ridge above glowing lava channels" if i<5 else "volcanic crater under an ash-filled sky"
        elif medieval: location="medieval castle courtyard" if i<5 else "castle ramparts at dusk"
        elif alien: location="alien crystal valley beneath a violet sky" if i<5 else "alien plateau overlooking distant moons"
        elif space: location="orbital station above an alien planet" if i<5 else "open space vista above a ringed planet"
        elif scifi: location="futuristic neon city" if i<5 else "skybridge overlooking the city"
        elif desert: location="vast desert ruins" if i<5 else "dune ridge at sunset"
        elif snow: location="frozen mountain path" if i<5 else "ice valley at dawn"
        elif dojo: location="ancient Japanese temple courtyard"
        else: location="misty cinematic woodland" if i<5 else "wide fantasy overlook"
        if fight:
            atmosphere = "rain, backlit mist, wet reflections, blue and crimson rim lights"
        elif horror: atmosphere="cold fog, sparse moonlight, deep shadow and drifting dust"
        elif underwater: atmosphere="volumetric blue rays, floating particles, caustic light patterns and slow drifting vegetation"
        elif volcano: atmosphere="ash fall, heat shimmer, ember particles and red-orange lava bounce light"
        elif medieval: atmosphere="weathered stone, torchlight, banners moving in the wind and low atmospheric mist"
        elif alien: atmosphere="violet nebula haze, bioluminescent crystals, alien spores and two distant moons"
        elif space: atmosphere="deep starfield, drifting orbital dust, glowing nebulae and cold planetary rim light"
        elif scifi: atmosphere="neon reflections, volumetric haze, distant holograms and moving lights"
        elif desert: atmosphere="warm dust, wind streaks and long golden shadows"
        elif snow: atmosphere="windblown snow, pale blue atmosphere and crisp rim lighting"
        elif dojo: atmosphere="paper lanterns, drifting leaves and warm dusk light"
        else: atmosphere="soft fog, layered foliage, drifting particles and cinematic depth"
        if fight:
            dialogue_lines=[]
            short_form = duration < 22
            if i==0:
                dialogue_lines=[make_dialogue("dlg-01",hero_id,"Aku tidak akan mundur.",start+.35,"firm determination")]
                if not short_form:
                    dialogue_lines.append(make_dialogue("dlg-02",opponent_id,"Kalau begitu, tunjukkan kekuatanmu.",start+2.25,"confident challenge"))
            elif i==2:
                dialogue_lines=[make_dialogue("dlg-03",hero_id,"Sekarang giliranku!",start+d*.46,"angry determined")]
            elif i==4:
                dialogue_lines=[make_dialogue("dlg-04",opponent_id,"Mustahil...!",start+d*.70,"shocked")]
            elif i==5 and not short_form:
                dialogue_lines=[make_dialogue("dlg-05",hero_id,"Pertarungan ini belum selesai.",start+d*.12,"calm determined")]
        elif portal:
            dialogue_lines=[]
            if i==0: dialogue_lines=[make_dialogue("dlg-01",hero_id,"Aku tersesat. Ini bukan tempat yang kukenal.",start+d*.16,"tired, uneasy")]
            elif i==2 and opponent_id: dialogue_lines=[make_dialogue("dlg-02",opponent_id,"Selamat datang. Gerbang ini sudah lama menunggumu.",start+d*.23,"calm mysterious")]
            elif i==3: dialogue_lines=[make_dialogue("dlg-03",hero_id,"Kau... tahu namaku?",start+d*.25,"surprised, guarded")]
            elif i==5 and opponent_id: dialogue_lines=[make_dialogue("dlg-04",opponent_id,"Jangan percaya bayanganmu sendiri.",start+d*.32,"serious warning")]
        else:
            dialogue_lines=[]
            if i==0: dialogue_lines=[make_dialogue("dlg-01",hero_id,"Ada sesuatu yang tidak beres di sini.",start+d*.18,"curious, cautious")]
            elif i==2: dialogue_lines=[make_dialogue("dlg-02",hero_id,"Aku harus mencari tahu apa yang terjadi.",start+d*.35,"quiet determination")]
            elif i==4: dialogue_lines=[make_dialogue("dlg-03",hero_id,"Tidak ada jalan untuk kembali.",start+d*.40,"resolute")]
        shot_id=f"shot-{i+1:02d}-01"
        if fight:
            camera_start=[-4.8,2.4,12.5]; camera_end=[-3.2,2.0,10.0]
            if i in (1,2,3,4):
                camera_start=[-3.7,2.1,10.0]; camera_end=[-2.5,2.2,8.2]
            if i==4: camera_start=[-4.5,3.0,13]; camera_end=[-1.5,2.7,9.5]
            framing="wide two-shot" if i in (0,5) else "dynamic medium two-shot"
            camera_move="slow orbit" if i in (1,3) else ("impact push-in" if i==4 else "tracking combat camera")
        else:
            camera_start=[4.5,2.4,10.0] if i==0 else [2.8,2.3,7.5]
            camera_end=[1.6,2.2,7.0] if i==0 else [1.3,2.2,5.5]
            framing=["wide establishing","medium tracking","medium close-up","over-the-shoulder","dynamic wide","wide cinematic"][i]
            camera_move=["slow crane","slow push-in","slow dolly","over-shoulder drift","orbit","slow pull-back"][i]
        target=[0,1.1,0] if not fight else [0,1.05,0]
        camera_keys=[{"time":round(start,3),"position":camera_start,"target":target,"fov":42 if fight else 40},
                     {"time":round(end,3),"position":camera_end,"target":target,"fov":38 if fight else 36}]
        vfx=(['rain streaks','ground mist','energy sparks'] if fight else (['portal glow','volumetric rays','floating particles'] if portal and i in (2,3,4) else ['dust particles','environmental ambience']))
        lighting="Anime-cinematic key/fill/rim lighting with cel-shaded character materials; preserve readable silhouettes."
        if fight: lighting="Hard blue/crimson rim lights, directional key, wet ground reflections, strong impact flash accents."
        shot={"shotId":shot_id,"startSeconds":round(start,3),"durationSeconds":round(d,3),"framing":framing,
              "cameraMovement":camera_move,"lens":"28mm" if i in (0,5) else "35mm","action":hero_action,
              "lighting":lighting,"vfx":vfx,"dialogueIds":[x["dialogueId"] for x in dialogue_lines],
              "continuityNotes":"Keep screen direction, costume, prop position and character scale consistent. Use eased continuous camera movement."}
        scene={"sceneId":f"scene-{i+1:02d}","title":scene_title,"location":location,
               "timeOfDay":"night" if fight or i<4 else "dawn","atmosphere":atmosphere,"purpose":purpose,
               "shots":[shot],"dialogue":dialogue_lines}
        scenes.append(scene)
        phases=phase_keys(start,d)
        expression_hero=("determined" if fight and i>=2 else ("alert" if i<3 else "curious"))
        hero_actor={"characterId":hero_id,"action":hero_action,"blocking":purpose,
                    "actionPhases":phases,"gaze":"track opponent's eyes and shoulders" if fight else "head and gaze lead turns; scan environment naturally",
                    "facialPerformance":[{"time":round(start,3),"expression":"alert" if i==0 else "focused","intensity":.45},
                                         {"time":round(start+d*.55,3),"expression":expression_hero,"intensity":.85}],
                    "audioReactive":{"voiceTrack":"audio/voice_track.wav","mouthMode":"viseme-driven","bodySway":.22},
                    "rootKeyframes":[{"time":round(start,3),"position":[0,0,0],"rotation":[0,0,0]},
                                      {"time":round(end,3),"position":[.08 if hero_action in ("walk","run") else 0,0,0],"rotation":[0,.05 if fight else 0,0]}]}
        actors=[hero_actor]
        combat_beats_hero=[]; combat_beats_rival=[]
        if fight and opponent_id:
            rival_actor={"characterId":opponent_id,"action":rival_action,"blocking":"Oppose the protagonist with clear distance, defensive pose, counter-attack and readable recoil.",
                         "actionPhases":phases,"gaze":"keep visual contact with protagonist; track incoming strike",
                         "facialPerformance":[{"time":round(start,3),"expression":"confident","intensity":.55},
                                              {"time":round(start+d*.62,3),"expression":"angry" if i<4 else "shocked","intensity":.9}],
                         "audioReactive":{"voiceTrack":"audio/voice_track.wav","mouthMode":"viseme-driven","bodySway":.18},
                         "rootKeyframes":[{"time":round(start,3),"position":[0,0,0],"rotation":[0,-.05,0]},
                                           {"time":round(end,3),"position":[-.10 if i==4 else 0,0,0],"rotation":[0,-.05,0]}]}
            # Two-sided, synchronized combat beats. Timings are absolute project seconds.
            def beat(move, offset, beat_dur, target, **extra):
                beat_start=start+offset
                impact=beat_start+beat_dur*.58
                return {"move":move,"startSeconds":round(beat_start,3),"durationSeconds":round(beat_dur,3),
                        "impactSeconds":round(impact,3),"target":target,"direction":"right" if target==opponent_id else "left",
                        "cameraKick":.32 if move in {"cross","roundhouse","jump_attack","knockback"} else .16,
                        "lunge":.24,"recoilDistance":.48,"vfx":["impact flash"] if move in {"cross","uppercut","roundhouse","jump_attack","knockback"} else [],**extra}
            if i==0:
                combat_beats_hero=[beat("guard",1.0,1.5,None)]
                combat_beats_rival=[beat("guard",1.0,1.5,None)]
            elif i==1:
                if sword_fight:
                    combat_beats_hero=[beat("sword_slash",.9,.78,opponent_id,hand="right"),beat("sword_thrust",2.0,.72,opponent_id,hand="right")]
                    combat_beats_rival=[beat("dodge",1.05,.55,hero_id,direction="left"),beat("parry",2.60,.55,hero_id,hand="right")]
                else:
                    combat_beats_hero=[beat("jab",.9,.62,opponent_id,hand="left"),beat("cross",2.0,.76,opponent_id,hand="right")]
                    combat_beats_rival=[beat("dodge",1.05,.55,hero_id,direction="left"),beat("hook",3.15,.72,hero_id,hand="right"),beat("hit_react",2.85,.72,hero_id)]
                    combat_beats_hero.append(beat("block",3.18,.55,opponent_id))
            elif i==2:
                combat_beats_rival=[beat("hook",.7,.72,hero_id,hand="right")]
                combat_beats_hero=[beat("block",.72,.58,opponent_id),beat("uppercut",2.35,.82,opponent_id,hand="right")]
                combat_beats_rival.append(beat("hit_react",2.55,.8,hero_id))
            elif i==3:
                if sword_fight:
                    combat_beats_hero=[beat("dodge",.55,.6,opponent_id,direction="left"),beat("parry",1.45,.62,opponent_id,hand="right"),beat("sword_slash",2.15,.82,opponent_id,hand="right"),beat("dodge",3.25,.55,opponent_id,direction="left")]
                    combat_beats_rival=[beat("sword_slash",1.05,.85,hero_id,hand="right"),beat("hit_react",2.25,.68,hero_id),beat("sword_thrust",3.08,.55,hero_id,hand="right")]
                else:
                    combat_beats_hero=[beat("dodge",.55,.6,opponent_id,direction="left"),beat("cross",2.15,.66,opponent_id),beat("parry",3.65,.55,opponent_id),beat("hit_react",1.40,.70,opponent_id)]
                    combat_beats_rival=[beat("roundhouse",1.05,.85,hero_id,leg="right"),beat("hit_react",2.25,.68,hero_id),beat("slash",3.9,.72,hero_id,hand="right")]
            elif i==4:
                finisher="sword_slash" if sword_fight else "jump_attack"
                combat_beats_hero=[beat(finisher,1.0,1.25,opponent_id,leg="right",hand="right",jumpHeight=.7),beat("cross",3.25,.65,opponent_id)]
                combat_beats_rival=[beat("block",1.05,.6,hero_id),beat("knockback",2.10,1.15,hero_id,direction="right"),beat("hit_react",3.45,.6,hero_id)]
            else:
                combat_beats_hero=[beat("guard",.8,1.3,None)]
                combat_beats_rival=[beat("guard",.5,1.6,None)]
            # The choreographies are authored against a nominal 4.5s action shot.
            # Scale timing as a block to fit short and long projects without clipping beats.
            combat_scale = d / 4.5
            for combat_beat in combat_beats_hero + combat_beats_rival:
                relative_start = float(combat_beat["startSeconds"]) - start
                scaled_duration = float(combat_beat["durationSeconds"]) * combat_scale
                # Keep a small safety margin inside the shot so short action cuts never clip beats.
                max_duration = max(0.28, d * 0.42)
                scaled_duration = min(scaled_duration, max_duration, max(0.20, d - 0.12))
                scaled_start = start + relative_start * combat_scale
                latest_start = max(start + 0.04, start + d - scaled_duration - 0.04)
                scaled_start = min(max(start + 0.04, scaled_start), latest_start)
                combat_beat["startSeconds"] = round(scaled_start, 3)
                combat_beat["durationSeconds"] = round(scaled_duration, 3)
                combat_beat["impactSeconds"] = round(min(scaled_start + scaled_duration * .58, scaled_start + scaled_duration - .02), 3)
                combat_beat["lunge"] = round(float(combat_beat.get("lunge", .24)) * min(1.25, max(.75, combat_scale)), 3)
                combat_beat["recoilDistance"] = round(float(combat_beat.get("recoilDistance", .48)) * min(1.2, max(.8, combat_scale)), 3)
            # Guarantee a timed defender response for every authored offensive contact.
            # The AI-authored block/parry/dodge/reaction is kept when it is already nearby;
            # otherwise add a short hit-react event on the target at the attack impact.
            hero_actor["combatBeats"] = combat_beats_hero
            rival_actor["combatBeats"] = combat_beats_rival
            actor_by_id = {hero_id: hero_actor, opponent_id: rival_actor}
            offensive_moves = {"jab", "cross", "hook", "uppercut", "punch", "kick", "roundhouse", "sweep", "jump_attack", "slash", "sword_slash", "thrust", "sword_thrust"}
            response_moves = {"block", "parry", "dodge", "hit_react", "knockback", "fall"}
            for source_actor in (hero_actor, rival_actor):
                for attack in list(source_actor.get("combatBeats", [])):
                    if attack.get("move") not in offensive_moves or not attack.get("target"):
                        continue
                    defender = actor_by_id.get(attack["target"])
                    if not defender:
                        continue
                    impact_time = float(attack["impactSeconds"])
                    has_response = any(
                        resp.get("move") in response_moves and
                        (abs(float(resp.get("startSeconds", -999)) - impact_time) <= .55 or
                         abs(float(resp.get("impactSeconds", -999)) - impact_time) <= .55)
                        for resp in defender.get("combatBeats", [])
                    )
                    if not has_response:
                        response_duration = min(.48, max(.24, d * .10))
                        response_start = max(start + .04, min(impact_time - .10, start + d - response_duration - .04))
                        defender.setdefault("combatBeats", []).append({
                            "move": "hit_react", "startSeconds": round(response_start, 3),
                            "durationSeconds": round(response_duration, 3),
                            "impactSeconds": round(min(impact_time, response_start + response_duration - .02), 3),
                            "target": source_actor["characterId"], "direction": "left" if source_actor["characterId"] == hero_id else "right",
                            "reactionTo": attack.get("move"), "cameraKick": .10, "lunge": 0.0,
                            "recoilDistance": .24, "vfx": ["contact flash"]
                        })
            hero_actor["combatBeats"]=combat_beats_hero
            rival_actor["combatBeats"]=combat_beats_rival
            actors.append(rival_actor)
        elif portal and opponent_id and i==2:
            actors.append({"characterId":opponent_id,"action":"wave","blocking":"Guardian appears through the portal and slowly raises one hand.",
                           "actionPhases":phases,"gaze":"look toward protagonist","facialPerformance":[{"time":round(start,3),"expression":"calm","intensity":.6}],
                           "audioReactive":{"voiceTrack":"audio/voice_track.wav","mouthMode":"viseme-driven","bodySway":.08}})
        cues=[]
        if fight:
            for cb in combat_beats_hero+combat_beats_rival:
                move=cb["move"]
                if move in {"jab","cross","hook","uppercut","kick","roundhouse","slash","sword_slash","sword_thrust","jump_attack"}:
                    cues.append({"time":cb["impactSeconds"],"cue":f"combat impact {move}"})
                    cues.append({"time":round(cb["startSeconds"]+.05,3),"cue":"fast blade whoosh" if "sword" in move or move=="slash" else "fast fight whoosh"})
        elif portal and i==2: cues.append({"time":round(start+.4,3),"cue":"portal shimmer and magic reveal"})
        else: cues.append({"time":round(start+.2,3),"cue":"cinematic transition whoosh"})
        motion_scenes.append({"sceneId":scene["sceneId"],"title":scene_title,"shots":[{
            "shotId":shot_id,"startSeconds":round(start,3),"durationSeconds":round(d,3),
            "camera":{"framing":framing,"movement":camera_move,"lens":shot["lens"],"keyframes":camera_keys},
            "actors":actors,"vfxEvents":[{"time":round(start+d*.35,3),"effect":v,"intensity":.75} for v in vfx],
            "audioCues":cues,"continuityNotes":shot["continuityNotes"]}]})
        cursor=end

    if fight:
        world_setting="anime combat arena with rain, reflective ground and dramatic rim lighting" if not scifi else "futuristic neon combat courtyard"
    elif portal: world_setting="misty forest with an ancient portal leading to a floating fantasy kingdom"
    elif underwater: world_setting="underwater reef and lost submerged city with volumetric light shafts"
    elif volcano: world_setting="volcanic landscape with lava channels, ash and basalt formations"
    elif medieval: world_setting="medieval castle and stone courtyard with towers, banners and torchlight"
    elif alien: world_setting="alien crystal landscape with bioluminescence and distant moons"
    elif space: world_setting="orbital sci-fi environment with alien planet and starfield"
    elif scifi: world_setting="futuristic neon city environment"
    elif horror: world_setting="dark fog-covered mystery environment"
    elif desert: world_setting="wind-swept desert ruins"
    elif snow: world_setting="snow-covered mountain environment"
    elif dojo: world_setting="Japanese temple courtyard"
    else: world_setting="cinematic woodland adventure environment"
    world={"setting":world_setting,"geography":"A coherent navigable stage with a clear action area, foreground, midground and background.",
           "visualMotifs":["anime-cinematic silhouette lighting","layered atmospheric depth","secondary environmental motion","controlled accent particles"],
           "worldRules":["Maintain screen direction and spatial continuity.","Keep characters grounded and correctly scaled.","Avoid static holds longer than four frames unless intentionally dramatic.","Use motivated lighting and VFX tied to story beats."]}

    project={"schemaVersion":"1.0.0","projectId":project_id,"title":title,"logline":prompt,
      "createdAt":datetime.datetime.now(datetime.timezone.utc).isoformat(),"status":"planned","creativeBrief":prompt,
      "production":{"visualStyle":"anime-cinematic-3d","genre":["action","anime"] if fight else (["fantasy","adventure","isekai"] if portal else ["original-animation"]),
                    "aspectRatio":args.aspect_ratio,"width":width,"height":height,"fps":args.fps,"targetDurationSeconds":duration,
                    "projectMode":args.mode if args.mode!="auto" else "zero-asset","allowProceduralCharacters":True,"allowProceduralWorld":True},
      "worldBible":world,"characters":characters,"scenes":scenes,"assets":[],
      "audio":{"mode":"tts","voiceRequired":True,"voiceoverPath":None,"voiceoverScript":None,"voiceoverLines":[],
               "voiceoverCharacterId":hero_id,"voiceoverLanguage":DEFAULT_DIALOGUE_LANGUAGE,"voiceEngine":"auto","voiceEnabled":True,
               "allowGuideVoice":True,"musicEnabled":True,"soundEffectsEnabled":True,
               "musicMood":"anime cinematic orchestral action with strings, taiko-like percussion and emotional brass" if fight else "cinematic anime mystery and fantasy wonder",
               "musicToVoiceDb":-6.0,"sfxToVoiceDb":-9.0,"piperSpeakerIds":{},"timingMaster":"authored-dialogue"},
      "motionControl":{"enabled":True,"fps":args.fps,"voiceSensitivity":1.55,"musicSensitivity":1.15,"motionSensitivity":1.25,
                       "noiseFloor":0.008,"attackMs":40,"releaseMs":145,"deterministic":True},
      "render":{"engine":"threejs-playwright","outputFormat":"mp4","quality":"preview","outputPath":f"renders/{project_id}.mp4",
                "previewPath":f"renders/{project_id}-preview.mp4","showCaptions":False,"contactSheet":True}}

    out=Path(args.output_dir)/project_id
    (out/"animation").mkdir(parents=True,exist_ok=True);(out/"audio").mkdir(parents=True,exist_ok=True);(out/"renders").mkdir(parents=True,exist_ok=True)
    (out/"assets"/"models").mkdir(parents=True,exist_ok=True)
    (out/"project.json").write_text(json.dumps(project,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"storyboard.json").write_text(json.dumps({"projectId":project_id,"title":title,"scenes":scenes},indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"character_bible.json").write_text(json.dumps(characters,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"world_bible.json").write_text(json.dumps(world,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"dialogue.json").write_text(json.dumps([{"sceneId":s["sceneId"],"dialogue":s["dialogue"]} for s in scenes if s["dialogue"]],indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    motion={"schemaVersion":"1.6.0","source":"zero-asset procedural choreography; Claude may enrich this plan without changing its timing master",
            "fps":args.fps,"timeBase":"absolute video seconds","characters":[{"characterId":c["characterId"],"name":c["name"],
            "rigProfile":"procedural-anime-humanoid-v2","continuity":c["wardrobe"],"appearance":c.get("appearance",{}),
            "facialControls":{"jaw":"jawOpen","blink":"blinkLeft/blinkRight","brows":"browInnerUp","smile":"mouthSmile","visemes":["aa","ih","ou","ee","oh"]}}
            for c in characters],"scenes":motion_scenes}
    (out/"animation"/"motion_plan.json").write_text(json.dumps(motion,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (out/"README.md").write_text(f"# {title}\n\n{prompt}\n\nMode: zero-asset procedural production. Characters, world, dialogue, original music and motion are generated by NEXORA.\n",encoding="utf-8")
    print((out/"project.json").resolve())

if __name__=="__main__": main()
