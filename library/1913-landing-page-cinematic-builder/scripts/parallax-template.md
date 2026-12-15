# ParallaxHero Template (React)

## Componente Base

```jsx
import React, { useEffect, useRef } from 'react';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const ParallaxHero = ({ videoSrc, title, subtitle }) => {
  const containerRef = useRef(null);
  const videoRef = useRef(null);

  useEffect(() => {
    const video = videoRef.current;
    
    // Scrubbing Logic
    if (video) {
      gsap.to(video, {
        currentTime: video.duration || 10,
        ease: "none",
        scrollTrigger: {
          trigger: containerRef.current,
          start: "top top",
          end: "bottom top",
          scrub: 1,
          pin: true
        }
      });
    }
  }, []);

  return (
    <section ref={containerRef} className="parallax-hero">
      <video ref={videoRef} src={videoSrc} muted playsInline autoPlay />
      <div className="content">
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
    </section>
  );
};

export default ParallaxHero;
```
