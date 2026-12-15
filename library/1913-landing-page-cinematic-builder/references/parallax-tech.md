# Parallax Technical Reference

## Scroll-Scrubbing Best Practices

### Video Scrubbing
Para sincronizar um vídeo com o scroll de forma suave:
1. **Keyframes:** O vídeo deve ser codificado com um intervalo de keyframe de 1 (GOP de 1). Isso permite que o navegador acesse qualquer frame instantaneamente sem lag.
2. **GSAP Logic:**
   ```javascript
   gsap.to(video, {
     currentTime: video.duration,
     scrollTrigger: {
       trigger: "#hero",
       start: "top top",
       end: "bottom top",
       scrub: 1
     }
   });
   ```

### Canvas-Based Frames (WebP)
Para sequências de alta fidelidade:
1. **Sprite Sheets / Sequences:** Pré-carregar frames em um array de imagens.
2. **Draw Loop:** No evento de scroll, desenhar o frame correspondente ao `(currentScroll / totalScroll) * totalFrames`.

---

## Easing Functions
Para "Design Premium", evite o easing linear. Use `Power2.out` ou `CustomEase` para simular inércia realista.
- **GSAP:** `ease: "power2.out"` ou uma curva de Bezier customizada.

## Cloudflare R2 Integration
- Ative o **Content-Type** correto (`video/mp4` ou `image/webp`).
- Utilize a URL pública rápida (bucket-public-url).
