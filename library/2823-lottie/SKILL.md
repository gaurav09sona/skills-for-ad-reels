---
name: lottie
description: Vector motion and micro-interaction skill inspired by diffusionstudio/lottie. Integrates production-ready Lottie animations for deal closing milestones, scanner radars, and UI state feedback.
---

# Lottie Micro-Interactions Skill

Inspired by [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie), this skill integrates high-fidelity, lightweight vector animations into critical user milestones and state changes.

---

## 1. Key Application Milestones

| Milestone | Animation Type | Visual Feedback |
| :--- | :--- | :--- |
| **Satış Kapatıldı (WON / Deal Closed)** | Celebratory Vector Star / Check | Dynamic emerald pulse and victory particle burst celebrating closed revenue. |
| **Harita & Web Tarama (Live Scraping)** | Radar Pulse / Scanner Ring | Concentric radar rings simulating real-time geographic scraping without UI jitter. |
| **Boş Durumlar (Empty State)** | Minimal Search Radar / Glass Compass | Subtle, looping vector motion inviting the user to start their first search. |

---

## 2. Technical Guidelines

- **Zero Heavy Bundles:** Use lightweight Lottie web player (`lottie-web` or canvas/SVG renderer via CDN) with fallback to clean CSS/SVG keyframes.
- **Accessible Motion:** Respect `prefers-reduced-motion: reduce`. When active, animations instantly snap to their completed state.
- **Strictly No Emojis:** All animations are purely vector-based SVG geometries (geometric rings, checkmarks, stars, shield badges).
