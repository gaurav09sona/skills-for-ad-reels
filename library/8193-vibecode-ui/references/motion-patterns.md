# Motion and 3D Patterns for Vibecode UI

This reference provides established, premium patterns for implementing "insane level" UI effects. Use these snippets to inject life into the UI.

## 1. Advanced 3D Elements (React Three Fiber)

A premium UI often includes a hero section with an interactive 3D element.

### Floating 3D Object
```tsx
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Float, Environment, ContactShadows } from '@react-three/drei';

export const Hero3D = () => {
  return (
    <div className="h-[500px] w-full">
      <Canvas camera={{ position: [0, 0, 5], fov: 45 }}>
        <Environment preset="city" />
        <Float speed={2} rotationIntensity={1} floatIntensity={2}>
          <mesh>
            <torusKnotGeometry args={[1, 0.3, 128, 64]} />
            <meshStandardMaterial color="#4f46e5" metalness={0.8} roughness={0.2} />
          </mesh>
        </Float>
        <ContactShadows position={[0, -1.5, 0]} opacity={0.5} scale={10} blur={2} far={4} />
        <OrbitControls enableZoom={false} autoRotate />
      </Canvas>
    </div>
  );
}
```

## 2. Scroll Animations (Framer Motion)

Elements should fade and slide in as the user scrolls down the page.

### Scroll Reveal Container
```tsx
import { motion } from 'framer-motion';
import { ReactNode } from 'react';

export const ScrollReveal = ({ children }: { children: ReactNode }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 40 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-100px" }}
      transition={{ duration: 0.7, ease: [0.22, 1, 0.36, 1] }}
    >
      {children}
    </motion.div>
  );
}
```

## 3. Micro-interactions and Dynamic Transitions

Buttons and cards should react dynamically to user input.

### The "Magnetic" Button
```tsx
import { motion } from 'framer-motion';
import { useRef, useState } from 'react';

export const MagneticButton = ({ children }: { children: React.ReactNode }) => {
  const ref = useRef<HTMLButtonElement>(null);
  const [position, setPosition] = useState({ x: 0, y: 0 });

  const handleMouse = (e: React.MouseEvent<HTMLButtonElement>) => {
    const { clientX, clientY } = e;
    const { height, width, left, top } = ref.current!.getBoundingClientRect();
    const middleX = clientX - (left + width / 2);
    const middleY = clientY - (top + height / 2);
    setPosition({ x: middleX * 0.1, y: middleY * 0.1 });
  };

  const reset = () => {
    setPosition({ x: 0, y: 0 });
  };

  return (
    <motion.button
      ref={ref}
      onMouseMove={handleMouse}
      onMouseLeave={reset}
      animate={{ x: position.x, y: position.y }}
      transition={{ type: "spring", stiffness: 150, damping: 15, mass: 0.1 }}
      className="px-6 py-3 rounded-full bg-white text-black font-medium hover:scale-105 active:scale-95 transition-transform"
    >
      {children}
    </motion.button>
  );
}
```

## 4. Advanced CSS: Blurs and Mesh Gradients

### Glassmorphism (Backdrop Blur)
```tsx
export const GlassCard = ({ children }: { children: React.ReactNode }) => {
  return (
    <div className="bg-white/10 backdrop-blur-md border border-white/20 rounded-2xl p-6 shadow-xl shadow-black/5">
      {children}
    </div>
  );
}
```

### Procedural Mesh Gradient Background
Instead of static images, use dynamic CSS radial gradients for a modern look.
```tsx
export const MeshGradientBg = () => {
  return (
    <div className="absolute inset-0 -z-10 h-full w-full bg-slate-950">
      <div className="absolute top-0 -left-4 w-72 h-72 bg-purple-500 rounded-full mix-blend-multiply filter blur-2xl opacity-70 animate-blob"></div>
      <div className="absolute top-0 -right-4 w-72 h-72 bg-yellow-500 rounded-full mix-blend-multiply filter blur-2xl opacity-70 animate-blob animation-delay-2000"></div>
      <div className="absolute -bottom-8 left-20 w-72 h-72 bg-pink-500 rounded-full mix-blend-multiply filter blur-2xl opacity-70 animate-blob animation-delay-4000"></div>
    </div>
  );
}
```