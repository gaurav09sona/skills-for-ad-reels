# Voice Personas for Qwen TTS (Reels)

Use these personas with the `qwen-tts-voice-clone` skill.

## Tech / AI Reels

**"Direct Founder"**
```
Young male, 28-32, calm but direct, slight Indian accent, thoughtful pauses, tech founder energy
```

**"Energetic Builder"**
```
Male, 25-30, high energy, West Coast, fast but clear, startup founder vibe, slightly informal
```

**"Thoughtful Engineer"**
```
Male, 30s, measured pace, British RP, precise, slightly dry humor, senior engineer tone
```

## Motivational / Creator Reels

**"Warm Coach"**
```
Female, 28-35, warm, encouraging, slight American accent, therapist-meets-coach energy
```

**"No-BS Mentor"**
```
Male, 35-40, gravelly, direct, East Coast, no filler words, battle-tested founder tone
```

**"Gen-Z Storyteller"**
```
Female, 22-26, casual, enthusiastic, vocal fry on occasion, TikTok-native energy
```

## Educational / Explainer Reels

**"Documentary Narrator"**
```
Male, 40s, deep, calm, British RP, BBC documentary style, authoritative but not cold
```

**"Patient Teacher"**
```
Female, 30s, clear, warm, slightly slow pace, excellent enunciation, high school teacher energy
```

**"Curious Explorer"**
```
Male, 30s, slightly fast, excited about topic, American, science communicator style (like Vsauce but calmer)
```

## B2B / Professional Reels

**"Confident Executive"**
```
Male, 40s, polished, slight East Coast, measured, boardroom energy, trustworthy
```

**"Sharp Strategist"**
```
Female, 35-40, crisp, intelligent, slight European accent, McKinsey consultant energy
```

## How to Use

```bash
cd ~/clawd/Qwen-tts-voice-clone

# Design a new voice persona
python voice_design.py \
  --text "The hook line for your reel." \
  --instruct "Young male, 28-32, calm but direct, slight Indian accent, thoughtful pauses" \
  --language English

# Then clone that voice for consistency across all lines
python design_then_clone.py \
  --persona "Young male, 28-32, calm but direct..." \
  --ref-sentence "The hook line for your reel." \
  --text "Line 1" "Line 2" "Line 3" "CTA line" \
  --language English
```

## Best Practices for Reels

1. **Consistency wins** — Use the same persona across an entire series
2. **Generate reference first** — Always create a reference sentence before cloning
3. **Match energy to content** — High-energy hook needs high-energy voice
4. **Slight accent = memorable** — Perfect neutral accents get forgotten
5. **Pacing matters** — Slightly slower than natural speech = more authority

## Recommended Default Personas by Reel Type

| Reel Type | Recommended Persona |
|-----------|---------------------|
| AI/Tech explainer | Direct Founder |
| Motivational | Warm Coach or No-BS Mentor |
| Product demo | Confident Executive |
| Hot take / contrarian | Energetic Builder |
| Deep technical | Thoughtful Engineer |
| Storytelling | Gen-Z Storyteller or Documentary Narrator |