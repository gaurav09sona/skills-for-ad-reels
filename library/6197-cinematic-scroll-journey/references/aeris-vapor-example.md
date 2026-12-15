# AERIS VAPOR — Complete Brand Implementation Example

## Brand Brief
- **Product:** Aeris Vapor — Trans-Stratospheric Autonomous Drone
- **Industry:** Autonomous Aviation & Atmospheric Science  
- **Persona:** Sleek aerodynamic stealth, high-altitude wind tunnels, ice-cold sky tones
- **Accent Color:** `#38bdf8` (ice blue) + `#e0e0e0` (titanium white)
- **Background:** `#050a0f` (cold near-black with blue undertone)

## AI Video Prompt Used

```
Extreme macro continuous 8-second camera sequence. Starts on micro-textured 
carbon fiber drone surface with water condensation streaking at high speed 
(0.0s–1.5s), flies into a narrow titanium supersonic air intake duct with 
ice-blue vapor trails forming over variable intake vanes (1.5s–3.5s), glides 
across the anti-reflective violet coating of a solid-state optical lidar lens 
pulsing with invisible IR grid lines (3.5s–5.5s), exits through a trailing 
edge wing slot into open blue sky above clouds (5.5s–7.0s), ending in a wide 
hero reveal of the aerodynamic Aeris Vapor autonomous glider banking 
effortlessly against a golden sunset stratosphere (7.0s–8.0s).
Ultra-wide cinematic aspect ratio. Photorealistic. Physically accurate 
materials. Strong forward parallax. Single continuous motion. No cuts. 
Restrained natural color grading.
```

## Design Tokens (index.css overrides)

```css
:root {
  --accent: #38bdf8;
  --bg-deep: #020810;
  --bg-base: #050a0f;
  --text-warm: #f0f4f8;
}
```

## SCENES Configuration (HeroScroller.tsx)

```typescript
const SCENES = [
  {
    in: 0.05, peak: 0.16, out: 0.28,
    bg: 'from-slate-900/30',
    chapter: '01 · MICRO-RIBLET SHARK-SKIN SURFACE',
    annotations: [
      {
        id: 'a1', from: 'left', x: '6%', y: '20%',
        title: 'DRAG REDUCTION SURFACE',
        sub: 'Carbon Composite Riblet Matrix',
        body: 'Micro-textured riblet structures engineered to reduce boundary layer drag by 34%, mimicking shark-skin hydrodynamics at supersonic velocity.',
      },
      {
        id: 'a2', from: 'top', x: '55%', y: '12%',
        title: 'CONDENSATION STREAKING',
        sub: 'High-Velocity Moisture Dynamics',
        body: 'Water condensation droplets streak in laminar flow patterns, confirming zero-separation aerodynamic surface performance at Mach 0.92.',
      },
    ],
  },
  {
    in: 0.30, peak: 0.42, out: 0.52,
    bg: 'from-cyan-950/30',
    chapter: '02 · SUPERSONIC RAMJET INTAKE',
    annotations: [
      {
        id: 'b1', from: 'right', x: '52%', y: '18%',
        title: 'TITANIUM VARIABLE VANES',
        sub: 'Adaptive Intake Geometry',
        body: 'Variable geometry titanium intake vanes modulate airflow from subsonic to supersonic conditions, maintaining optimal compression ratio throughout the envelope.',
      },
      {
        id: 'b2', from: 'bottom', x: '8%', y: '56%',
        title: 'ICE-BLUE VAPOR TRAILS',
        sub: 'Compressible Flow Visualization',
        body: 'Condensation vapor trails form as adiabatic cooling reduces temperature below dew point inside the duct — a natural compressible flow indicator.',
      },
    ],
  },
  {
    in: 0.55, peak: 0.68, out: 0.76,
    bg: 'from-violet-950/25',
    chapter: '03 · SOLID-STATE LIDAR OPTICAL LENS',
    annotations: [
      {
        id: 'c1', from: 'left', x: '6%', y: '28%',
        title: 'VIOLET ANTI-REFLECTIVE COATING',
        sub: 'Precision Optical Stack',
        body: 'Plasma-deposited anti-reflective coating eliminates surface glare across 400–1600nm wavelength band, enabling clean IR lidar pulse transmission and reception.',
      },
      {
        id: 'c2', from: 'top', x: '56%', y: '14%',
        title: 'INVISIBLE IR GRID PULSE',
        sub: 'Solid-State LiDAR Array',
        body: '256-beam solid-state lidar pulses at 20MHz, constructing a 3D point cloud of terrain 350 meters ahead with centimeter-level spatial resolution.',
      },
    ],
  },
  {
    in: 0.79, peak: 0.89, out: 0.98,
    bg: 'from-amber-950/20',
    chapter: '04 · HERO REVEAL · STRATOSPHERIC GLIDER',
    annotations: [
      {
        id: 'd1', from: 'right', x: '52%', y: '15%',
        title: 'AERIS VAPOR AUTONOMOUS GLIDER',
        sub: 'Trans-Stratospheric Configuration',
        body: 'Operating between FL450 and FL620, the Aeris Vapor maintains station for 36 hours on solar-hydrogen hybrid power with zero acoustic signature at altitude.',
      },
      {
        id: 'd2', from: 'bottom', x: '8%', y: '58%',
        title: 'GOLDEN SUNSET STRATOSPHERE',
        sub: 'Silent Inertial Dominance',
        body: 'Banking at 1.2G at FL520, wing loading of 42 kg/m², natural laminar flow maintained across 94% of the chord — no turbulence, no sound, pure performance.',
      },
    ],
  },
];
```

## GALLERY_ITEMS Configuration (AsymmetricGallery.tsx)

```typescript
const GALLERY_ITEMS = [
  {
    id: '01', title: 'RIBLET SURFACE MATRIX',
    category: 'AERODYNAMIC ENGINEERING',
    spec: 'MACH 0.92 · BOUNDARY LAYER FLOW',
    src: '/images/surface.png',
    aspectRatio: 'aspect-[4/3]', col: 'left',
    desc: 'Micro-structured riblet arrays reduce turbulent skin friction by 34% across the entire wetted area of the carbon composite fuselage skin.',
  },
  {
    id: '02', title: 'INTAKE VANE ASSEMBLY',
    category: 'PROPULSION SYSTEMS',
    spec: 'TITANIUM GRADE 5 · -60°C RATED',
    src: '/images/intake.png',
    aspectRatio: 'aspect-[3/4]', col: 'right',
    desc: 'Variable geometry titanium vanes manufactured via electron beam melting, capable of continuous adjustment from 0° to 45° in under 80 milliseconds.',
  },
  {
    id: '03', title: 'LIDAR OPTICAL DOME',
    category: 'SENSOR ARCHITECTURE',
    spec: 'SOLID-STATE · 256 BEAMS · 20 MHZ',
    src: '/images/lidar.png',
    aspectRatio: 'aspect-[3/4]', col: 'left',
    desc: 'Monolithic fused-silica optical dome with plasma-deposited violet anti-reflective stack, certified for thermal shock across a 160°C operational envelope.',
  },
  {
    id: '04', title: 'STRATOSPHERIC MISSION',
    category: 'AUTONOMOUS OPERATIONS',
    spec: 'FL620 · 36H ENDURANCE · SILENT',
    src: '/images/mission.png',
    aspectRatio: 'aspect-[4/3]', col: 'right',
    desc: 'Solar-hydrogen hybrid power train delivers 36 hours of continuous stratospheric station-keeping with zero acoustic signature and sub-meter GPS accuracy.',
  },
];
```

## Footer Contact

```
CONCIERGE@AERIS-VAPOR.COM
```

## Marquee Text Lines

```typescript
// Row 1 (leftward, outline):
"TRANS-STRATOSPHERIC AUTONOMOUS FLIGHT · SOLID-STATE LIDAR SUPREMACY"

// Row 2 (rightward, accent fill):
"ZERO ACOUSTIC SIGNATURE · MACH 0.92 LAMINAR FLOW DOMINANCE"

// Row 3 (leftward, subtle):
"CARBON COMPOSITE RIBLET SURFACE · 36 HOUR SOLAR-HYDROGEN ENDURANCE"
```
