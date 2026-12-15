---
user-invocable: true
name: lib-reanimated
description: React Native Reanimated patterns — worklets, shared values, animated values, runOnJS. Use when working with Reanimated animations, worklets, or shared values.
---
user-invocable: true

# React Native Reanimated

## Worklets

- **`console.log` works directly in Reanimated worklets** — no `runOnJS` wrapper needed.
- **But `runOnJS(console.log)` crashes** — wrap it: `const log = (msg: string) => console.log(msg); runOnJS(log)(...)`

## Animated Values

- **When Animated.Value appears broken, verify the value source is actually updated.** Old `Animated.Value` objects initialized at mount may never get connected to the actual value. Trace the chain: who creates it → who updates it → who reads it.
- **Animated values that fire on every transform (pan + zoom) block the JS thread.** e.g. `zoomAnimatedValue` fires ~15x/sec during panning. Fix: track last value and skip if unchanged: `if (Math.abs(value - lastRef.current) < 0.01) return`
