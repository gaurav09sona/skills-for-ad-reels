---
name: voix-off
description: Écrire, produire et caler une voix off en français pour une vidéo SOLID (texte minuté par scène, enregistrement par Toavina ou voix de synthèse Piper, intégration dans Remotion et sous-titres).
---

# Voix off SOLID

## 1. Écrire le texte
- Une phrase par scène, lue en moins de temps que la scène (≈ 2,5 mots par seconde).
- Tutoiement, phrases courtes, mots simples ; ton chaleureux d'un commerçant à un autre.
- Écrire le texte minuté dans le `storyboard.md` de la vidéo (colonne « Voix off »).

## 2. Produire la voix (au choix)
**a. Enregistrement par Toavina (recommandé pour la confiance locale)** : enregistrer au téléphone, dans une pièce calme, à 20 cm, une phrase par fichier (`scene-1.m4a`, `scene-2.m4a`…) ou tout d'un trait. Envoyer les fichiers dans la discussion. Claude les nettoie :
`ffmpeg -i scene-1.m4a -af "highpass=f=80,afftdn=nf=-25,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16" assets/voix/<video>/scene-1.wav`

**b. Voix de synthèse Piper (gratuite, hors ligne)** : nécessite l'accès réseau à `huggingface.co` (à autoriser une fois dans l'environnement cloud).
```bash
pip install piper-tts
python3 -m piper.download_voices fr_FR-siwis-medium   # ou fr_FR-tom-medium (voix d'homme)
echo "Ton cahier déborde ?" | python3 -m piper -m fr_FR-siwis-medium -f assets/voix/<video>/scene-1.wav
```
Toujours prévenir que c'est une voix de synthèse ; ne jamais la présenter comme une vraie personne ou une cliente.

## 3. Intégrer dans Remotion
- Fichiers dans `assets/voix/<video>/scene-N.wav`.
- Dans chaque scène : `<Sequence from={8}><Audio src={staticFile("voix/<video>/scene-N.wav")} /></Sequence>`.
- Mesurer la durée de chaque fichier (`getAudioDuration`, voir `remotion-best-practices`) et allonger la scène si la voix dépasse.
- Baisser la musique à 0,15-0,2 pendant la voix (volume en fonction de l'image).
- Sous-titres : afficher la phrase en bas de l'écran (au-dessus de 1630 px), mot par mot, avec `@remotion/captions` si le minutage mot à mot est disponible.
