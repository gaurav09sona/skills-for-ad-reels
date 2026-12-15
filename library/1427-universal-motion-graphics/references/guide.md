# Storyboard e motion graphics

1. Defina a mensagem por beat, a duração em frames e o formato. Exemplo a 30 fps. Frames 0–59 apresentam o problema, 60–149 mostram o produto, 150–239 entregam prova e CTA.
2. Registre fonte de cada tempo falado. Se houver WAV final, extraia marcadores desse WAV e confira cortes no áudio renderizado.
3. Faça primeiro um animatic em resolução menor. Confira quadro inicial, pontos de corte, legibilidade das legendas e quadro final. Reserve região segura para a UI da plataforma.
4. Use as mesmas fontes, sincronização e seeds na prévia e no render. Pause efeitos de alta frequência e preserve texto legível por tempo suficiente.
5. Verifique contêiner, duração, dimensões, taxa de quadros, áudio e atribuições. Um teste de código sozinho só valida a composição estática.

- [Remotion](https://www.remotion.dev/docs/)
- [Motion Canvas](https://motioncanvas.io/docs/)
- [FFmpeg ffprobe](https://ffmpeg.org/ffprobe.html)
