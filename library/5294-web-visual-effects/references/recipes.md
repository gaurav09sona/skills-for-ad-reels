# Common Recipes — web-visual-effects

Full working code for each recipe. Open the section matching the task.

## Contents

- [GSAP Scroll-Triggered Animation](#gsap-scroll-triggered-animation)
- [Lenis Smooth Scroll](#lenis-smooth-scroll)
- [Basic Fragment Shader (fullscreen effect)](#basic-fragment-shader-fullscreen-effect)
- [Canvas Particle System Skeleton](#canvas-particle-system-skeleton)
- [Three.js Post-Processing Pipeline](#threejs-post-processing-pipeline)
- [VFX.js Liquid Distortion on Hover](#vfxjs-liquid-distortion-on-hover)
- [VFX.js Displacement Map Effect](#vfxjs-displacement-map-effect)
- [VFX.js Custom Shader](#vfxjs-custom-shader)
- [VFX.js Image Sequence Transition](#vfxjs-image-sequence-transition)
- [VFX.js Mouse-Reactive Distortion](#vfxjs-mouse-reactive-distortion)
- [VFX.js Multi-Effect Layer](#vfxjs-multi-effect-layer)
- [VFX.js Glitch Effect](#vfxjs-glitch-effect)

---

## GSAP Scroll-Triggered Animation
```javascript
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
gsap.registerPlugin(ScrollTrigger);

gsap.from('.hero-title', {
  y: 100,
  opacity: 0,
  duration: 1.2,
  ease: 'power3.out',
  scrollTrigger: {
    trigger: '.hero-section',
    start: 'top 80%',
    end: 'top 20%',
    toggleActions: 'play none none reverse',
  }
});

// Pin + scrub for cinematic sequences
gsap.to('.panels', {
  xPercent: -100 * (panels.length - 1),
  ease: 'none',
  scrollTrigger: {
    trigger: '.panels-container',
    pin: true,
    scrub: 1,
    end: () => `+=${document.querySelector('.panels-container').offsetWidth}`,
  }
});
```

## Lenis Smooth Scroll
```javascript
import Lenis from 'lenis';

const lenis = new Lenis({
  duration: 1.2,
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  smoothWheel: true,
});

// Connect to GSAP ScrollTrigger
lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);

function raf(time) {
  lenis.raf(time);
  requestAnimationFrame(raf);
}
requestAnimationFrame(raf);
```

## Basic Fragment Shader (fullscreen effect)
```html
<canvas id="shader-canvas"></canvas>
<script>
const canvas = document.getElementById('shader-canvas');
const gl = canvas.getContext('webgl2');

const fragSource = `#version 300 es
precision highp float;
uniform float u_time;
uniform vec2 u_resolution;
out vec4 fragColor;

void main() {
  vec2 uv = gl_FragCoord.xy / u_resolution;
  vec3 col = 0.5 + 0.5 * cos(u_time + uv.xyx + vec3(0, 2, 4));
  fragColor = vec4(col, 1.0);
}`;

const vertSource = `#version 300 es
in vec4 a_position;
void main() { gl_Position = a_position; }`;

// Compile, link, fullscreen quad, and animate...
</script>
```

## Canvas Particle System Skeleton
```javascript
class Particle {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.vx = (Math.random() - 0.5) * 2;
    this.vy = (Math.random() - 0.5) * 2;
    this.life = 1.0;
    this.decay = 0.003 + Math.random() * 0.008;
    this.size = 2 + Math.random() * 4;
  }

  update() {
    this.x += this.vx;
    this.y += this.vy;
    this.life -= this.decay;
  }

  draw(ctx) {
    ctx.globalAlpha = this.life;
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
    ctx.fill();
  }
}

const particles = [];

function animate() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Spawn new particles (e.g., at mouse position)
  for (let i = 0; i < 3; i++) {
    particles.push(new Particle(mouseX, mouseY));
  }

  // Update and draw
  for (let i = particles.length - 1; i >= 0; i--) {
    particles[i].update();
    particles[i].draw(ctx);
    if (particles[i].life <= 0) particles.splice(i, 1);
  }

  requestAnimationFrame(animate);
}
```

## Three.js Post-Processing Pipeline
```javascript
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { FilmPass } from 'three/addons/postprocessing/FilmPass.js';

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));

// Bloom
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight),
  0.8,  // strength
  0.4,  // radius
  0.85  // threshold
);
composer.addPass(bloom);

// Film grain + scanlines
const film = new FilmPass(0.25, false);
composer.addPass(film);

// In animation loop: composer.render() instead of renderer.render()
```

## VFX.js Liquid Distortion on Hover
```html
<!DOCTYPE html>
<html>
<head>
  <style>
    .vfx-image {
      width: 600px;
      height: 400px;
      cursor: pointer;
    }
  </style>
</head>
<body>
  <img class="vfx-image" src="hero.jpg" alt="Hero">
  <script src="https://cdn.jsdelivr.net/npm/vfx-js@1/dist/vfx.min.js"></script>
  <script>
    // Initialize VFX for the image
    const vfxImage = VFX.add(document.querySelector('.vfx-image'), {
      shader: 'rgbShift',
      overflow: 100  // Extra canvas space for displacement overflow
    });

    // Animate on hover
    vfxImage.uniforms.amount = 0.0;
    
    vfxImage.addEventListener('mouseenter', () => {
      vfxImage.uniforms.amount = 0.5;
      vfxImage.uniforms.angle = Math.random() * Math.PI * 2;
    });
    
    vfxImage.addEventListener('mouseleave', () => {
      vfxImage.uniforms.amount = 0.0;
    });
  </script>
</body>
</html>
```

## VFX.js Displacement Map Effect
```javascript
import VFX from 'vfx-js';

// Add displacement effect using a noise texture
const hero = VFX.add(document.querySelector('.hero-image'), {
  shader: 'displacement',
  overflow: 200,
  map: 'noise-texture.jpg'  // Displacement map (white = max displacement)
});

// Animate displacement strength on scroll
window.addEventListener('scroll', () => {
  const scrollY = window.scrollY;
  hero.uniforms.amount = Math.min(scrollY / 500, 1.0);
});
```

## VFX.js Custom Shader
```javascript
import VFX from 'vfx-js';

// Register a custom shader
VFX.registerShader('waterRipple', {
  uniforms: {
    time: { value: 0.0 },
    amplitude: { value: 0.02 },
    frequency: { value: 10.0 }
  },
  fragmentShader: `
    uniform sampler2D texture;
    uniform vec2 resolution;
    uniform float time;
    uniform float amplitude;
    uniform float frequency;
    varying vec2 vUv;

    void main() {
      vec2 uv = vUv;
      
      // Create ripple distortion
      float dist = length(uv - 0.5);
      float ripple = sin(dist * frequency - time * 3.0) * amplitude;
      
      vec2 offset = normalize(uv - 0.5) * ripple;
      vec2 distortedUv = uv + offset;
      
      gl_FragColor = texture2D(texture, distortedUv);
    }
  `
});

// Apply custom shader
const element = VFX.add(document.querySelector('.water-image'), {
  shader: 'waterRipple'
});

// Animate time uniform
function animate() {
  element.uniforms.time = performance.now() * 0.001;
  requestAnimationFrame(animate);
}
animate();
```

## VFX.js Image Sequence Transition
```javascript
import VFX from 'vfx-js';
import { gsap } from 'gsap';

// Create transition between two images
const container = document.querySelector('.image-container');
const img1 = container.querySelector('.image-1');
const img2 = container.querySelector('.image-2');

const transition = VFX.add(container, {
  shader: 'displacement',
  map: 'displacement-map.jpg',
  overflow: 150
});

// Transition animation
function transitionImages() {
  gsap.timeline()
    .to(transition.uniforms, {
      amount: 1.0,
      duration: 1.2,
      ease: 'power2.inOut'
    })
    .set(img1, { opacity: 0 })
    .set(img2, { opacity: 1 })
    .to(transition.uniforms, {
      amount: 0.0,
      duration: 1.2,
      ease: 'power2.inOut'
    });
}

// Trigger every 5 seconds
setInterval(transitionImages, 5000);
```

## VFX.js Mouse-Reactive Distortion
```javascript
import VFX from 'vfx-js';

const image = VFX.add(document.querySelector('.interactive-image'), {
  shader: 'rgbShift',
  overflow: 100
});

let mouseX = 0, mouseY = 0;
let targetX = 0, targetY = 0;

// Track mouse position
image.addEventListener('mousemove', (e) => {
  const rect = e.target.getBoundingClientRect();
  targetX = (e.clientX - rect.left) / rect.width - 0.5;
  targetY = (e.clientY - rect.top) / rect.height - 0.5;
});

image.addEventListener('mouseleave', () => {
  targetX = 0;
  targetY = 0;
});

// Smooth interpolation
function animate() {
  mouseX += (targetX - mouseX) * 0.1;
  mouseY += (targetY - mouseY) * 0.1;
  
  // Map mouse position to effect parameters
  image.uniforms.amount = Math.sqrt(mouseX * mouseX + mouseY * mouseY) * 0.8;
  image.uniforms.angle = Math.atan2(mouseY, mouseX);
  
  requestAnimationFrame(animate);
}
animate();
```

## VFX.js Multi-Effect Layer
```javascript
import VFX from 'vfx-js';

// Layer multiple effects on the same element
const element = document.querySelector('.multi-effect');

// Effect 1: Base RGB shift
const layer1 = VFX.add(element, {
  shader: 'rgbShift',
  overflow: 50
});

// Effect 2: Film grain overlay
const layer2 = VFX.add(element, {
  shader: 'noise',
  overflow: 0
});

// Sync both effects
function animate() {
  const time = performance.now() * 0.001;
  
  // Pulsing RGB shift
  layer1.uniforms.amount = 0.3 + Math.sin(time) * 0.2;
  
  // Animated grain
  layer2.uniforms.time = time;
  layer2.uniforms.amount = 0.15;
  
  requestAnimationFrame(animate);
}
animate();
```

## VFX.js Glitch Effect
```javascript
import VFX from 'vfx-js';

const glitchElement = VFX.add(document.querySelector('.glitch-img'), {
  shader: 'glitch',
  overflow: 80
});

// Trigger random glitch bursts
function triggerGlitch() {
  const intensity = Math.random() * 0.8 + 0.2;
  const duration = 100 + Math.random() * 200;
  
  glitchElement.uniforms.amount = intensity;
  glitchElement.uniforms.seed = Math.random();
  
  setTimeout(() => {
    glitchElement.uniforms.amount = 0;
  }, duration);
  
  // Next glitch in 2-6 seconds
  setTimeout(triggerGlitch, 2000 + Math.random() * 4000);
}

triggerGlitch();
```
