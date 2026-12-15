---
name: magic-portfolio-builder
description: Provides high-level architectural and creative guidance for building a unique, GSAP-powered portfolio for Fatima-Zahrae Bazaz. Trigger this skill for any tasks related to portfolio UI, animations, tech-stack implementation, or when the user requests work on their personal portfolio website.
---

# Magic Portfolio Builder

This skill serves as the **Master Blueprint** for creating Fatima-Zahrae Bazaz's personal portfolio—a visually breathtaking, professionally engineered showcase that embodies a "Magic/Epic" aesthetic. Every component must feel custom-built, kinetic, and immersive.

## Developer Profile

**Fatima-Zahrae Bazaz** is a Full-stack Software Engineer and UI/UX Designer with expertise in:
- **Backend**: Node.js, Fastify, TypeScript, C/C++, SQLite
- **Frontend**: React.js, Next.js, HTML5, CSS3, Tailwind CSS
- **Design Tools**: Figma, Photoshop, Affinity
- **Systems**: Docker, Linux, Git
- **Notable Projects**: ft_transcendence (real-time multiplayer ping-pong platform), ft_irc (IRC server in C++), Inception (Docker multi-service deployment)

The portfolio must reflect her unique blend of technical prowess and aesthetic sensibility.

---

## Goal: The Gold Standard

Create a portfolio that is:
1. **Unforgettable**: Visitors remember it weeks later because of its distinctive aesthetic and interaction design
2. **Professional**: Demonstrates engineering excellence through clean code architecture and performance
3. **Interactive**: Uses GSAP to create kinetic, physics-based interactions that respond to user input
4. **Unique**: Zero generic templates—every component is custom-crafted for this specific identity

---

## Core Aesthetic Principles

### The "Magic/Epic" Visual Language

**Primary Palette:**
- **Deep Black** (#0a0a0f, #000000) - Primary background
- **Amethyst Purple** (#9d4edd, #c77dff) - Primary accent
- **Electric Purple** (#7b2cbf, #5a189a) - Interactive elements
- **Midnight Violet** (#240046, #10002b) - Depth layers
- **Subtle White** (#f8f9fa, #e0e1dd) - Text and highlights

**Visual Motifs:**
- **Glassmorphism**: Frosted glass effects with backdrop-blur, subtle borders, and layered transparency
- **Aura Effects**: Glowing halos around interactive elements that pulse and shift
- **3D Parallax**: Multi-layered depth with scroll-triggered motion at different speeds
- **Anime-Inspired Elements**: Sharp geometric shapes, dynamic light streaks, floating particles
- **Magnetic Interactions**: Elements that "attract" the cursor, creating physics-based micro-interactions

### Typography Rules

**Display Typography:**
- Primary: **Orbitron** (for headings, hero text) - futuristic, geometric, tech-forward
- Secondary: **Space Grotesk** (for sub-headings) - modern, clean, distinctive
- Avoid: Inter, Roboto, Arial, system fonts

**Body Typography:**
- Primary: **Outfit** or **DM Sans** - highly readable, professional
- Code Snippets: **JetBrains Mono** or **Fira Code** - developer-appropriate monospace

**Typographic Treatments:**
- Kinetic typography using GSAP SplitText (letters animate in on scroll)
- Gradient text fills using `background-clip: text`
- Variable font weight animations on hover
- Text shadows with purple glow effects

---

## Technical Architecture

### Tech Stack (Non-Negotiable)

```
Framework:        Next.js 14+ (App Router)
Language:         TypeScript (strict mode)
Styling:          Tailwind CSS 3.4+
Animation:        GSAP 3.12+ (ScrollTrigger, SplitText, DrawSVG)
State:            React Context API or Zustand (for theme, cursor state)
Forms:            React Hook Form + Zod validation
Deployment:       Vercel
Analytics:        Optional (Vercel Analytics or Plausible)
```

### Project Structure

```
portfolio/
├── app/
│   ├── layout.tsx              # Root layout with theme provider
│   ├── page.tsx                # Home page
│   ├── about/
│   ├── projects/
│   ├── contact/
│   └── globals.css             # Global styles + Tailwind imports
├── components/
│   ├── ui/
│   │   ├── Navbar.tsx          # Glassmorphic navigation
│   │   ├── CustomCursor.tsx    # Magnetic cursor
│   │   ├── ThemeToggle.tsx     # Dark/Light mode switch
│   │   └── ScrollProgress.tsx  # Scroll indicator
│   ├── sections/
│   │   ├── Hero.tsx            # Dark aura hero
│   │   ├── Projects.tsx        # 3D card stack
│   │   ├── Skills.tsx          # Interactive skill clouds
│   │   └── Contact.tsx         # Animated contact form
│   └── animations/
│       ├── ParallaxSection.tsx
│       ├── MagneticElement.tsx
│       └── GlowEffect.tsx
├── lib/
│   ├── gsap.ts                 # GSAP configuration
│   ├── utils.ts                # Utility functions
│   └── constants.ts            # Color palette, breakpoints
├── public/
│   ├── fonts/                  # Self-hosted fonts
│   ├── images/                 # Optimized images
│   └── models/                 # 3D models (if using Three.js)
└── styles/
    └── animations.css          # Reusable animation classes
```

---

## Implementation Guide: Core Components

### 1. Glassmorphic Navbar

**Design Requirements:**
- Blurs content beneath it dynamically
- Sticky positioning with scroll-triggered background opacity
- Logo on left, nav links center, theme toggle on right
- Purple glow on hover states
- Mobile: Animated hamburger menu with fullscreen overlay

**Code Pattern:**

```tsx
// components/ui/Navbar.tsx
'use client';
import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export default function Navbar() {
  const navRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const nav = navRef.current;
    if (!nav) return;

    gsap.to(nav, {
      backgroundColor: 'rgba(10, 10, 15, 0.8)',
      backdropFilter: 'blur(12px)',
      scrollTrigger: {
        trigger: document.body,
        start: 'top top',
        end: '100px top',
        scrub: true,
      },
    });
  }, []);

  return (
    <nav
      ref={navRef}
      className="fixed top-0 left-0 right-0 z-50 transition-all duration-300
                 border-b border-purple-500/10 bg-black/40 backdrop-blur-sm"
    >
      <div className="container mx-auto px-6 py-4 flex justify-between items-center">
        {/* Logo with glow effect */}
        <div className="text-2xl font-orbitron font-bold">
          <span className="bg-gradient-to-r from-purple-400 to-pink-600 
                         bg-clip-text text-transparent
                         drop-shadow-[0_0_20px_rgba(157,78,221,0.6)]">
            FZ
          </span>
        </div>

        {/* Nav Links */}
        <ul className="hidden md:flex gap-8 font-outfit">
          {['About', 'Projects', 'Skills', 'Contact'].map((item) => (
            <li key={item}>
              <a
                href={`#${item.toLowerCase()}`}
                className="relative group text-gray-300 hover:text-purple-400 
                         transition-colors duration-300"
              >
                {item}
                <span className="absolute -bottom-1 left-0 w-0 h-0.5 
                               bg-gradient-to-r from-purple-400 to-pink-600
                               group-hover:w-full transition-all duration-300" />
              </a>
            </li>
          ))}
        </ul>

        {/* Theme Toggle */}
        <ThemeToggle />
      </div>
    </nav>
  );
}
```

**Tailwind Config Extension:**

```js
// tailwind.config.ts
module.exports = {
  theme: {
    extend: {
      fontFamily: {
        orbitron: ['Orbitron', 'sans-serif'],
        outfit: ['Outfit', 'sans-serif'],
        space: ['Space Grotesk', 'sans-serif'],
      },
      colors: {
        dark: {
          primary: '#0a0a0f',
          secondary: '#10002b',
        },
        purple: {
          electric: '#7b2cbf',
          amethyst: '#9d4edd',
          midnight: '#240046',
        },
      },
      backdropBlur: {
        xs: '2px',
      },
    },
  },
  plugins: [
    require('@tailwindcss/forms'),
  ],
};
```

---

### 2. Hero Section: Dark Aura Background

**Design Requirements:**
- Animated gradient mesh background with floating particles
- Kinetic typography: Name splits into letters that fade in sequentially
- Tagline appears with magnetic hover effect
- Scroll indicator with pulsing animation
- Background responds to mouse movement (parallax)

**Code Pattern:**

```tsx
// components/sections/Hero.tsx
'use client';
import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { TextPlugin } from 'gsap/TextPlugin';

gsap.registerPlugin(TextPlugin);

export default function Hero() {
  const heroRef = useRef<HTMLDivElement>(null);
  const nameRef = useRef<HTMLHeadingElement>(null);
  const particlesRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Kinetic typography animation
    const letters = nameRef.current?.querySelectorAll('.letter');
    
    gsap.fromTo(
      letters,
      { opacity: 0, y: 50, rotationX: -90 },
      {
        opacity: 1,
        y: 0,
        rotationX: 0,
        stagger: 0.05,
        duration: 1,
        ease: 'back.out(1.7)',
        delay: 0.5,
      }
    );

    // Particle float animation
    const particles = particlesRef.current?.querySelectorAll('.particle');
    particles?.forEach((particle) => {
      gsap.to(particle, {
        y: `random(-100, 100)`,
        x: `random(-100, 100)`,
        duration: `random(3, 6)`,
        repeat: -1,
        yoyo: true,
        ease: 'sine.inOut',
      });
    });

    // Mouse movement parallax
    const handleMouseMove = (e: MouseEvent) => {
      const { clientX, clientY } = e;
      const xPercent = (clientX / window.innerWidth - 0.5) * 20;
      const yPercent = (clientY / window.innerHeight - 0.5) * 20;

      gsap.to('.aura-layer', {
        x: xPercent,
        y: yPercent,
        duration: 0.5,
        ease: 'power2.out',
      });
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  return (
    <section
      ref={heroRef}
      className="relative min-h-screen flex items-center justify-center overflow-hidden"
    >
      {/* Animated Background Layers */}
      <div className="absolute inset-0 bg-dark-primary">
        {/* Gradient Mesh */}
        <div className="aura-layer absolute inset-0 bg-gradient-to-br 
                      from-purple-midnight via-purple-electric to-purple-amethyst 
                      opacity-20 blur-3xl" />
        
        {/* Floating Particles */}
        <div ref={particlesRef} className="absolute inset-0">
          {[...Array(20)].map((_, i) => (
            <div
              key={i}
              className="particle absolute w-1 h-1 bg-purple-400 rounded-full
                       shadow-[0_0_10px_rgba(157,78,221,0.8)]"
              style={{
                left: `${Math.random() * 100}%`,
                top: `${Math.random() * 100}%`,
              }}
            />
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="relative z-10 text-center px-6">
        <h1
          ref={nameRef}
          className="text-6xl md:text-8xl font-orbitron font-bold mb-6"
        >
          {'Fatima-Zahrae Bazaz'.split('').map((letter, i) => (
            <span
              key={i}
              className="letter inline-block bg-gradient-to-b 
                       from-white to-purple-300 bg-clip-text text-transparent
                       drop-shadow-[0_0_30px_rgba(157,78,221,0.8)]"
            >
              {letter === ' ' ? '\u00A0' : letter}
            </span>
          ))}
        </h1>

        <p className="text-xl md:text-2xl font-outfit text-gray-300 mb-8">
          Full-Stack Engineer · UI/UX Designer · Magic Creator
        </p>

        {/* CTA Button */}
        <a
          href="#projects"
          className="inline-block px-8 py-4 bg-gradient-to-r 
                   from-purple-electric to-purple-amethyst rounded-full
                   font-outfit font-semibold text-white
                   shadow-[0_0_40px_rgba(157,78,221,0.6)]
                   hover:shadow-[0_0_60px_rgba(157,78,221,0.9)]
                   hover:scale-105 transition-all duration-300"
        >
          Explore My Work
        </a>
      </div>

      {/* Scroll Indicator */}
      <div className="absolute bottom-8 left-1/2 -translate-x-1/2 animate-bounce">
        <div className="w-6 h-10 border-2 border-purple-400 rounded-full
                      flex justify-center pt-2">
          <div className="w-1 h-3 bg-purple-400 rounded-full animate-pulse" />
        </div>
      </div>
    </section>
  );
}
```

---

### 3. Projects Section: 3D Stacked Cards

**Design Requirements:**
- Cards arranged in a 3D perspective stack
- On scroll, cards animate in and fan out
- Each card tilts on hover (3D transform)
- Glassmorphic card design with project thumbnails
- Purple glow border on hover
- Click to expand with smooth modal transition

**Code Pattern:**

```tsx
// components/sections/Projects.tsx
'use client';
import { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const projects = [
  {
    title: 'ft_transcendence',
    description: 'Real-time multiplayer ping-pong platform with Fastify backend',
    tech: ['TypeScript', 'Fastify', 'SQLite', 'Docker'],
    image: '/projects/transcendence.png',
    link: 'https://github.com/...',
  },
  {
    title: 'ft_irc',
    description: 'IRC server built in C++ with socket-based architecture',
    tech: ['C++', 'Network Programming', 'Multi-threading'],
    image: '/projects/irc.png',
    link: 'https://github.com/...',
  },
  // Add more projects...
];

export default function Projects() {
  const sectionRef = useRef<HTMLElement>(null);
  const cardsRef = useRef<HTMLDivElement[]>([]);

  useEffect(() => {
    const cards = cardsRef.current;

    // Stagger animation on scroll
    gsap.fromTo(
      cards,
      {
        opacity: 0,
        y: 100,
        rotationY: -15,
        scale: 0.9,
      },
      {
        opacity: 1,
        y: 0,
        rotationY: 0,
        scale: 1,
        stagger: 0.2,
        duration: 1,
        ease: 'power3.out',
        scrollTrigger: {
          trigger: sectionRef.current,
          start: 'top center',
          end: 'bottom center',
          toggleActions: 'play none none reverse',
        },
      }
    );
  }, []);

  return (
    <section
      ref={sectionRef}
      id="projects"
      className="py-20 px-6 bg-dark-primary relative overflow-hidden"
    >
      {/* Section Title */}
      <h2 className="text-5xl font-orbitron font-bold text-center mb-16
                   bg-gradient-to-r from-purple-400 to-pink-600 
                   bg-clip-text text-transparent">
        Featured Projects
      </h2>

      {/* Project Cards Grid */}
      <div className="max-w-6xl mx-auto grid md:grid-cols-2 lg:grid-cols-3 gap-8
                    perspective-1000">
        {projects.map((project, index) => (
          <div
            key={project.title}
            ref={(el) => {
              if (el) cardsRef.current[index] = el;
            }}
            className="group relative bg-gradient-to-br from-purple-900/10 to-black/40
                     backdrop-blur-md border border-purple-500/20 rounded-2xl
                     p-6 hover:border-purple-400/60 transition-all duration-300
                     hover:shadow-[0_0_40px_rgba(157,78,221,0.4)]
                     hover:scale-105 cursor-pointer
                     transform-gpu preserve-3d"
            style={{ transformStyle: 'preserve-3d' }}
            onMouseMove={(e) => {
              const card = e.currentTarget;
              const rect = card.getBoundingClientRect();
              const x = e.clientX - rect.left;
              const y = e.clientY - rect.top;
              const centerX = rect.width / 2;
              const centerY = rect.height / 2;
              const rotateX = (y - centerY) / 10;
              const rotateY = (centerX - x) / 10;

              gsap.to(card, {
                rotationX: rotateX,
                rotationY: rotateY,
                duration: 0.3,
                ease: 'power2.out',
              });
            }}
            onMouseLeave={(e) => {
              gsap.to(e.currentTarget, {
                rotationX: 0,
                rotationY: 0,
                duration: 0.5,
                ease: 'elastic.out(1, 0.3)',
              });
            }}
          >
            {/* Project Image */}
            <div className="relative h-48 mb-4 rounded-lg overflow-hidden">
              <img
                src={project.image}
                alt={project.title}
                className="w-full h-full object-cover group-hover:scale-110 
                         transition-transform duration-500"
              />
              <div className="absolute inset-0 bg-gradient-to-t 
                           from-purple-900/80 to-transparent opacity-0 
                           group-hover:opacity-100 transition-opacity duration-300" />
            </div>

            {/* Project Info */}
            <h3 className="text-2xl font-space font-bold text-white mb-2">
              {project.title}
            </h3>
            <p className="text-gray-400 font-outfit mb-4 line-clamp-2">
              {project.description}
            </p>

            {/* Tech Stack Tags */}
            <div className="flex flex-wrap gap-2 mb-4">
              {project.tech.map((tech) => (
                <span
                  key={tech}
                  className="px-3 py-1 bg-purple-500/20 border border-purple-400/30
                           rounded-full text-xs text-purple-300 font-outfit"
                >
                  {tech}
                </span>
              ))}
            </div>

            {/* View Link */}
            <a
              href={project.link}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 text-purple-400 
                       hover:text-purple-300 font-outfit font-semibold
                       transition-colors duration-300"
            >
              View Project
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} 
                      d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </a>
          </div>
        ))}
      </div>
    </section>
  );
}
```

---

### 4. Custom Magnetic Cursor

**Design Requirements:**
- Replace default cursor with custom design
- Magnetic effect: cursor "snaps" toward interactive elements
- Scale and color change on hover states
- Trailing particle effect
- Hide on mobile devices

**Code Pattern:**

```tsx
// components/ui/CustomCursor.tsx
'use client';
import { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';

export default function CustomCursor() {
  const cursorRef = useRef<HTMLDivElement>(null);
  const cursorDotRef = useRef<HTMLDivElement>(null);
  const [isHovering, setIsHovering] = useState(false);

  useEffect(() => {
    const cursor = cursorRef.current;
    const cursorDot = cursorDotRef.current;
    if (!cursor || !cursorDot) return;

    // Hide default cursor
    document.body.style.cursor = 'none';

    const handleMouseMove = (e: MouseEvent) => {
      const { clientX, clientY } = e;

      // Move cursor
      gsap.to(cursor, {
        x: clientX - 20,
        y: clientY - 20,
        duration: 0.3,
        ease: 'power2.out',
      });

      gsap.to(cursorDot, {
        x: clientX - 4,
        y: clientY - 4,
        duration: 0.1,
      });

      // Magnetic effect on interactive elements
      const target = e.target as HTMLElement;
      const interactiveElement = target.closest('a, button, [data-magnetic]');

      if (interactiveElement) {
        const rect = interactiveElement.getBoundingClientRect();
        const centerX = rect.left + rect.width / 2;
        const centerY = rect.top + rect.height / 2;
        const deltaX = (centerX - clientX) * 0.3;
        const deltaY = (centerY - clientY) * 0.3;

        gsap.to(cursor, {
          x: clientX - 20 + deltaX,
          y: clientY - 20 + deltaY,
          scale: 1.5,
          duration: 0.3,
        });

        setIsHovering(true);
      } else {
        gsap.to(cursor, { scale: 1, duration: 0.3 });
        setIsHovering(false);
      }
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
      document.body.style.cursor = 'auto';
    };
  }, []);

  return (
    <div className="hidden md:block pointer-events-none fixed inset-0 z-[9999]">
      {/* Cursor Ring */}
      <div
        ref={cursorRef}
        className={`absolute w-10 h-10 border-2 rounded-full transition-colors duration-300
                  ${isHovering 
                    ? 'border-purple-400 bg-purple-400/20' 
                    : 'border-purple-300/50 bg-transparent'}`}
      />
      {/* Cursor Dot */}
      <div
        ref={cursorDotRef}
        className="absolute w-2 h-2 bg-purple-400 rounded-full"
      />
    </div>
  );
}
```

---

### 5. Dark/Light Mode Toggle

**Design Requirements:**
- Switch that feels like "turning on a light"
- Uses React Context for global state
- Smooth transition between themes
- Sun/Moon icon morphs using SVG animation
- CSS variables update in real-time

**Code Pattern:**

```tsx
// components/ui/ThemeToggle.tsx
'use client';
import { useEffect, useState } from 'react';
import gsap from 'gsap';

export default function ThemeToggle() {
  const [isDark, setIsDark] = useState(true);

  useEffect(() => {
    // Load saved preference
    const saved = localStorage.getItem('theme');
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    const initialTheme = saved || (prefersDark ? 'dark' : 'light');
    setIsDark(initialTheme === 'dark');
  }, []);

  const toggleTheme = () => {
    const newTheme = isDark ? 'light' : 'dark';
    setIsDark(!isDark);
    localStorage.setItem('theme', newTheme);

    // Update CSS variables
    document.documentElement.classList.toggle('dark', !isDark);

    // Animate background transition
    gsap.to('body', {
      backgroundColor: !isDark ? '#0a0a0f' : '#f8f9fa',
      duration: 0.5,
      ease: 'power2.inOut',
    });
  };

  return (
    <button
      onClick={toggleTheme}
      className="relative w-16 h-8 bg-purple-500/20 rounded-full border border-purple-400/30
               hover:border-purple-400/60 transition-colors duration-300
               focus:outline-none focus:ring-2 focus:ring-purple-400/50"
      aria-label="Toggle theme"
    >
      {/* Slider */}
      <div
        className={`absolute top-1 left-1 w-6 h-6 bg-gradient-to-br 
                  from-purple-400 to-purple-600 rounded-full
                  shadow-[0_0_20px_rgba(157,78,221,0.6)]
                  transition-transform duration-300 ease-in-out
                  ${isDark ? 'translate-x-0' : 'translate-x-8'}`}
      >
        {/* Icon */}
        <svg
          className="w-full h-full p-1 text-white"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          {isDark ? (
            // Moon
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"
            />
          ) : (
            // Sun
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"
            />
          )}
        </svg>
      </div>
    </button>
  );
}
```

**Global CSS Variables:**

```css
/* app/globals.css */
@import 'tailwindcss/base';
@import 'tailwindcss/components';
@import 'tailwindcss/utilities';

:root {
  /* Light Mode */
  --bg-primary: #f8f9fa;
  --bg-secondary: #e0e1dd;
  --text-primary: #0a0a0f;
  --text-secondary: #5a5a5f;
  --accent-purple: #7b2cbf;
}

:root.dark {
  /* Dark Mode (Default) */
  --bg-primary: #0a0a0f;
  --bg-secondary: #10002b;
  --text-primary: #f8f9fa;
  --text-secondary: #c0c0c5;
  --accent-purple: #9d4edd;
}

body {
  background-color: var(--bg-primary);
  color: var(--text-primary);
  transition: background-color 0.5s ease, color 0.3s ease;
}

/* Custom Animations */
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-20px); }
}

@keyframes glow-pulse {
  0%, 100% { box-shadow: 0 0 20px rgba(157, 78, 221, 0.4); }
  50% { box-shadow: 0 0 40px rgba(157, 78, 221, 0.8); }
}

.animate-float {
  animation: float 3s ease-in-out infinite;
}

.animate-glow-pulse {
  animation: glow-pulse 2s ease-in-out infinite;
}
```

---

## GSAP Advanced Patterns

### Scroll-Triggered Reveals

```typescript
// lib/gsap.ts - Reusable scroll reveal utility
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export const scrollReveal = (element: HTMLElement, options = {}) => {
  const defaults = {
    opacity: 0,
    y: 100,
    duration: 1,
    ease: 'power3.out',
  };

  return gsap.fromTo(
    element,
    { ...defaults },
    {
      opacity: 1,
      y: 0,
      ...options,
      scrollTrigger: {
        trigger: element,
        start: 'top 80%',
        end: 'bottom 20%',
        toggleActions: 'play none none reverse',
        ...options.scrollTrigger,
      },
    }
  );
};

// Usage in component:
useEffect(() => {
  const elements = document.querySelectorAll('.reveal');
  elements.forEach((el) => scrollReveal(el as HTMLElement));
}, []);
```

### SVG Path Animation

```typescript
// Animate SVG paths drawing on scroll
import { DrawSVGPlugin } from 'gsap/DrawSVGPlugin';

gsap.registerPlugin(DrawSVGPlugin);

export const animateSVGPath = (pathElement: SVGPathElement) => {
  gsap.fromTo(
    pathElement,
    { drawSVG: '0%' },
    {
      drawSVG: '100%',
      duration: 2,
      ease: 'power2.inOut',
      scrollTrigger: {
        trigger: pathElement,
        start: 'top center',
        toggleActions: 'play none none reverse',
      },
    }
  );
};
```

### Kinetic Typography with SplitText

```typescript
// Split text into characters/words for animation
import { SplitText } from 'gsap/SplitText';

gsap.registerPlugin(SplitText);

export const animateText = (element: HTMLElement) => {
  const split = new SplitText(element, { type: 'chars, words' });

  gsap.fromTo(
    split.chars,
    {
      opacity: 0,
      y: 50,
      rotationX: -90,
    },
    {
      opacity: 1,
      y: 0,
      rotationX: 0,
      stagger: 0.03,
      duration: 0.8,
      ease: 'back.out(1.7)',
    }
  );

  return split; // Return for cleanup
};
```

---

## Performance Optimization

### 1. Image Optimization
- Use Next.js `<Image />` component with `priority` for above-fold images
- WebP format with AVIF fallback
- Lazy load images below the fold
- Implement blur placeholders

### 2. Code Splitting
- Dynamic imports for heavy components:
  ```tsx
  const Projects = dynamic(() => import('@/components/sections/Projects'), {
    loading: () => <Skeleton />,
  });
  ```

### 3. GSAP Performance
- Use `transform` and `opacity` only (GPU-accelerated)
- Set `force3D: true` for hardware acceleration
- Clean up ScrollTriggers on unmount:
  ```tsx
  useEffect(() => {
    // ... GSAP animations
    return () => ScrollTrigger.getAll().forEach(st => st.kill());
  }, []);
  ```

### 4. Font Loading
- Self-host fonts to avoid FOUT
- Use `font-display: swap` in `@font-face`
- Preload critical fonts:
  ```tsx
  // app/layout.tsx
  <link
    rel="preload"
    href="/fonts/Orbitron-Bold.woff2"
    as="font"
    type="font/woff2"
    crossOrigin="anonymous"
  />
  ```

---

## Integration: Fastify Backend into Next.js

Since Fatima-Zahrae has a Fastify/Node.js background, here's how to integrate a backend API:

### Option 1: Next.js API Routes (Recommended for Portfolio)

```typescript
// app/api/contact/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { z } from 'zod';

const contactSchema = z.object({
  name: z.string().min(2),
  email: z.string().email(),
  message: z.string().min(10),
});

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const { name, email, message } = contactSchema.parse(body);

    // Send email using Resend, SendGrid, etc.
    // await sendEmail({ to: 'fatima@example.com', from: email, subject: `Message from ${name}`, text: message });

    return NextResponse.json({ success: true });
  } catch (error) {
    return NextResponse.json({ error: 'Invalid input' }, { status: 400 });
  }
}
```

### Option 2: Separate Fastify Server (For Complex Backend)

```typescript
// server/index.ts (Fastify)
import Fastify from 'fastify';
import cors from '@fastify/cors';

const server = Fastify({ logger: true });

server.register(cors, {
  origin: ['http://localhost:3000', 'https://fatima-portfolio.vercel.app'],
});

server.post('/api/contact', async (request, reply) => {
  const { name, email, message } = request.body as any;
  // Handle contact form
  return { success: true };
});

server.listen({ port: 4000 }, (err) => {
  if (err) throw err;
  console.log('Fastify server running on http://localhost:4000');
});
```

Then fetch from Next.js frontend:
```tsx
const handleSubmit = async (data: FormData) => {
  const res = await fetch('http://localhost:4000/api/contact', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  // Handle response
};
```

---

## Constraints & Prohibitions

### ❌ FORBIDDEN PATTERNS

1. **Generic Templates**
   - No Bootstrap, Material-UI, or pre-built UI kits
   - No copied CodePen snippets without heavy customization
   - No "portfolio template" starting points

2. **Lazy Implementations**
   - No default Tailwind classes without customization
   - No CSS animations when GSAP provides superior control
   - No static images when SVG animations are possible

3. **Performance Anti-Patterns**
   - No inline styles (use Tailwind or CSS modules)
   - No `setInterval` for animations (use GSAP or requestAnimationFrame)
   - No heavy libraries (Framer Motion) when GSAP suffices

4. **Design Compromises**
   - No default color palettes—stick to the purple/black theme
   - No generic stock photos—use custom illustrations or real project screenshots
   - No "good enough" typography—every font choice must be intentional

### ✅ REQUIRED PRACTICES

1. **Every Component is Custom**
   - Build from scratch using Tailwind utilities
   - Add unique GSAP animations per section
   - Create bespoke hover states and micro-interactions

2. **Performance First**
   - Target 90+ Lighthouse score
   - Lazy load everything below the fold
   - Optimize GSAP animations for 60fps

3. **Accessibility**
   - Semantic HTML5 elements
   - ARIA labels for interactive elements
   - Keyboard navigation support
   - Screen reader compatibility

4. **Mobile Excellence**
   - Touch-friendly interactive elements
   - Responsive breakpoints at `sm`, `md`, `lg`, `xl`, `2xl`
   - Disable heavy animations on mobile (use `matchMedia`)

---

## Development Workflow

### Phase 1: Foundation (Week 1)
1. Set up Next.js 14 with TypeScript and Tailwind
2. Configure GSAP, fonts, and color variables
3. Implement Navbar and ThemeToggle
4. Create Hero section with dark aura background

### Phase 2: Core Sections (Week 2)
1. Build Projects section with 3D cards
2. Create Skills section (animated skill clouds or interactive chart)
3. Develop About section (timeline with parallax)
4. Add Contact form with validation

### Phase 3: Polish (Week 3)
1. Implement CustomCursor
2. Add page transitions
3. Optimize performance (Lighthouse audit)
4. Add micro-interactions and hover states

### Phase 4: Deployment (Week 4)
1. Deploy to Vercel
2. Set up custom domain
3. Configure analytics
4. Final QA and bug fixes

---

## Testing Checklist

Before deployment, verify:

- [ ] All GSAP animations run at 60fps (use Chrome DevTools Performance tab)
- [ ] No layout shift (CLS < 0.1)
- [ ] Images optimized (WebP/AVIF, lazy loaded)
- [ ] Dark/Light mode persists across page reloads
- [ ] Custom cursor works smoothly on desktop
- [ ] Mobile navigation is touch-friendly
- [ ] Contact form validates and handles errors
- [ ] All links and CTAs are functional
- [ ] SEO meta tags are present (Open Graph, Twitter Card)
- [ ] Lighthouse score > 90 (Performance, Accessibility, Best Practices)

---

## Final Notes

This portfolio is **not** a template—it's a **custom work of art** that reflects Fatima-Zahrae's unique blend of engineering precision and design excellence. Every animation, color choice, and interaction must serve the goal of creating an unforgettable experience.

**Remember:**
- **Bold over safe**: Choose dramatic over subtle
- **Interactive over static**: Every section should respond to user input
- **Custom over convenient**: Build from scratch, not from templates
- **Performance over features**: 60fps is non-negotiable

When in doubt, ask: *"Would this portfolio make a visitor remember Fatima-Zahrae weeks later?"* If not, iterate until it does.

---

## Resources

**Documentation:**
- GSAP: https://greensock.com/docs/
- Next.js: https://nextjs.org/docs
- Tailwind CSS: https://tailwindcss.com/docs

**Inspiration:**
- Awwwards.com (for cutting-edge web design)
- Codrops (for interactive techniques)
- Bruno Simon's portfolio (https://bruno-simon.com) - 3D interaction gold standard
- Lynn Fisher's portfolio (https://lynnandtonic.com) - creative CSS mastery

**Design System:**
- Coolors.co - for palette variations
- Google Fonts (Orbitron, Outfit, Space Grotesk)
- Unsplash / Pexels - for placeholder images (replace with real project screenshots)

---

**End of SKILL.md**
