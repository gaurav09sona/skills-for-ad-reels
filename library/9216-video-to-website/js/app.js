/* ═══════════════════════════════════════════════
   FlowLink.us — Scroll-Driven Animation Engine
   Bidirectional video + welding text + CTA reveal
   ═══════════════════════════════════════════════ */

(function () {
  "use strict";

  /* ─── CONFIG ─── */
  const FRAME_COUNT = 121;
  const FRAME_SPEED = 1.05;      // Reduced to utilize the entire scroll depth
  const IMAGE_SCALE = 0.62;      // Reduced to condense images with black padding
  const FRAME_PATH = "frames2/frame_";
  const FRAME_EXT = ".webp";

  /* ─── STATE ─── */
  const frames = new Array(FRAME_COUNT);
  let currentFrame = 0;
  let bgColor = "#0a0a14";

  /* ─── DOM REFS ─── */
  const canvas = document.getElementById("canvas");
  const ctx = canvas.getContext("2d");
  const canvasWrap = document.getElementById("canvas-wrap");
  const scrollContainer = document.getElementById("scroll-container");
  const heroSection = document.getElementById("hero");
  const darkOverlay = document.getElementById("dark-overlay");
  const loader = document.getElementById("loader");
  const loaderBar = document.getElementById("loader-bar");
  const loaderPercent = document.getElementById("loader-percent");
  const weldingText = document.getElementById("welding-text");
  const weldingTextBg = document.getElementById("welding-text-bg");
  const weldingFill = document.getElementById("welding-text-fill");
  const ctaContainer = document.getElementById("cta-container");
  const sparkContainer = document.getElementById("spark-container");

  /* ═══════════════════════════════════════════════
     1. FRAME PRELOADER
     ═══════════════════════════════════════════════ */
  function padNum(n) {
    return String(n).padStart(4, "0");
  }

  function loadFrame(index) {
    return new Promise((resolve) => {
      const img = new Image();
      img.onload = () => {
        frames[index] = img;
        resolve(img);
      };
      img.onerror = () => resolve(null);
      img.src = FRAME_PATH + padNum(index + 1) + FRAME_EXT;
    });
  }

  // Phase 1: load first 10 frames — blocks init until we have enough to start
  async function preloadFirstBatch() {
    const count = Math.min(10, FRAME_COUNT);
    const batch = [];
    for (let i = 0; i < count; i++) {
      batch.push(loadFrame(i));
    }
    await Promise.all(batch);
    updateLoader(count, FRAME_COUNT);
  }

  // Phase 2: load remaining frames in the background (fire-and-forget)
  function preloadRemaining() {
    let loaded = Math.min(10, FRAME_COUNT);
    const total = FRAME_COUNT;
    const batchSize = 20;

    async function runBatches() {
      for (let start = 10; start < total; start += batchSize) {
        const batch = [];
        for (let i = start; i < Math.min(start + batchSize, total); i++) {
          batch.push(
            loadFrame(i).then(() => {
              loaded++;
              updateLoader(loaded, total);
            })
          );
        }
        await Promise.all(batch);
      }
    }
    runBatches(); // intentionally not awaited
  }

  function updateLoader(loaded, total) {
    const pct = Math.round((loaded / total) * 100);
    loaderBar.style.width = pct + "%";
    loaderPercent.textContent = pct + "%";
  }

  /* ═══════════════════════════════════════════════
     2. CANVAS RENDERER — Padded Cover Mode
     ═══════════════════════════════════════════════ */
  function resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    canvas.style.width = window.innerWidth + "px";
    canvas.style.height = window.innerHeight + "px";
    ctx.setTransform(1, 0, 0, 1, 0, 0); // reset transform before applying DPR scale
    ctx.scale(dpr, dpr);
    drawFrame(currentFrame);
  }


  function drawFrame(index) {
    const img = frames[index];
    if (!img) return;

    const cw = window.innerWidth;
    const ch = window.innerHeight;
    const iw = img.naturalWidth;
    const ih = img.naturalHeight;
    const scale = Math.max(cw / iw, ch / ih) * IMAGE_SCALE;
    const dw = iw * scale;
    const dh = ih * scale;
    const dx = (cw - dw) / 2;
    const dy = (ch - dh) / 2;

    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, cw, ch);
    ctx.drawImage(img, dx, dy, dw, dh);
  }

  /* ═══════════════════════════════════════════════
     3. LENIS SMOOTH SCROLL
     ═══════════════════════════════════════════════ */
  function initLenis() {
    const lenis = new Lenis({
      duration: 1.2,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      smoothWheel: true,
    });
    lenis.on("scroll", ScrollTrigger.update);
    gsap.ticker.add((time) => lenis.raf(time * 1000));
    gsap.ticker.lagSmoothing(0);
    return lenis;
  }

  /* ═══════════════════════════════════════════════
     4. HERO CIRCLE-WIPE TRANSITION
     ═══════════════════════════════════════════════ */
  function initHeroTransition() {
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;
        // Hero fades out quickly
        heroSection.style.opacity = Math.max(0, 1 - p * 15);

        // Canvas reveals via expanding circle
        const wipeProgress = Math.min(1, Math.max(0, (p - 0.005) / 0.06));
        const radius = wipeProgress * 80;
        canvasWrap.style.clipPath = `circle(${radius}% at 50% 50%)`;
      },
    });
  }

  /* ═══════════════════════════════════════════════
     5. FRAME-TO-SCROLL BINDING (Bidirectional)
     ═══════════════════════════════════════════════ */
  function initFrameScroll() {
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const accelerated = Math.min(self.progress * FRAME_SPEED, 1);
        const index = Math.min(
          Math.floor(accelerated * FRAME_COUNT),
          FRAME_COUNT - 1
        );
        if (index !== currentFrame) {
          currentFrame = index;
          requestAnimationFrame(() => drawFrame(currentFrame));
        }
      },
    });
  }

  /* ═══════════════════════════════════════════════
     6. SECTION ANIMATION SYSTEM (Bidirectional)
     ═══════════════════════════════════════════════ */
  function setupSections() {
    const containerH = scrollContainer.offsetHeight;

    document.querySelectorAll(".scroll-section").forEach((section) => {
      const enter = parseFloat(section.dataset.enter) / 100;
      const leave = parseFloat(section.dataset.leave) / 100;
      const type = section.dataset.animation;
      const persist = section.dataset.persist === "true";

      // Position section at midpoint of enter/leave range
      const midpoint = (enter + leave) / 2;
      section.style.top = (midpoint * 100) + "%";
      section.style.transform = "translateY(-50%)";

      if (type === "none") {
        // No GSAP timeline — just gate visibility so the welding section
        // and CTA can be seen and interacted with at the right scroll depth.
        ScrollTrigger.create({
          trigger: scrollContainer,
          start: "top top",
          end: "bottom bottom",
          scrub: true,
          onUpdate: (self) => {
            const p = self.progress;
            if (p >= enter && (persist || p <= leave)) {
              section.classList.add("visible");
            } else {
              section.classList.remove("visible");
            }
          },
        });
        return;
      }

      const children = section.querySelectorAll(
        ".section-label, .section-heading, .section-body, .glass-panel, .stat, .cta-heading, .cta-body, .cta-button, .cta-note"
      );

      const tl = gsap.timeline({ paused: true });

      switch (type) {
        case "fade-up":
          tl.from(children, { y: 50, opacity: 0, stagger: 0.12, duration: 0.9, ease: "power3.out" });
          break;
        case "slide-left":
          tl.from(children, { x: -80, opacity: 0, stagger: 0.14, duration: 0.9, ease: "power3.out" });
          break;
        case "slide-right":
          tl.from(children, { x: 80, opacity: 0, stagger: 0.14, duration: 0.9, ease: "power3.out" });
          break;
        case "scale-up":
          tl.from(children, { scale: 0.85, opacity: 0, stagger: 0.12, duration: 1.0, ease: "power2.out" });
          break;
        case "stagger-up":
          tl.from(children, { y: 60, opacity: 0, stagger: 0.15, duration: 0.8, ease: "power3.out" });
          break;
        case "clip-reveal":
          tl.from(children, { clipPath: "inset(100% 0 0 0)", opacity: 0, stagger: 0.15, duration: 1.2, ease: "power4.inOut" });
          break;
      }

      // Bind timeline progress to scroll (naturally bidirectional)
      ScrollTrigger.create({
        trigger: scrollContainer,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
        onUpdate: (self) => {
          const p = self.progress;
          const fadeIn = 0.03; // animation duration as fraction of scroll
          const visible = p >= enter && (persist || p <= leave);

          if (p >= enter && p <= enter + fadeIn) {
            // Fading in
            const prog = (p - enter) / fadeIn;
            tl.progress(Math.min(1, prog));
            section.classList.add("visible");
          } else if (p > enter + fadeIn && (persist || p <= leave)) {
            tl.progress(1);
            section.classList.add("visible");
          } else if (!persist && p > leave - fadeIn && p <= leave) {
            // Fading out
            const prog = 1 - (p - (leave - fadeIn)) / fadeIn;
            tl.progress(Math.max(0, prog));
            section.classList.add("visible");
          } else {
            tl.progress(0);
            section.classList.remove("visible");
          }
        },
      });
    });
  }

  /* ═══════════════════════════════════════════════
     7. DARK OVERLAY
     ═══════════════════════════════════════════════ */
  function initDarkOverlay() {
    const enter = 0.58;
    const leave = 0.74;
    const fadeRange = 0.04;

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;
        let opacity = 0;

        if (p >= enter - fadeRange && p <= enter) {
          opacity = (p - (enter - fadeRange)) / fadeRange;
        } else if (p > enter && p < leave) {
          opacity = 0.9;
        } else if (p >= leave && p <= leave + fadeRange) {
          opacity = 0.9 * (1 - (p - leave) / fadeRange);
        }

        darkOverlay.style.opacity = opacity;
      },
    });
  }

  /* ═══════════════════════════════════════════════
     8. MARQUEE
     ═══════════════════════════════════════════════ */
  function initMarquee() {
    document.querySelectorAll(".marquee-wrap").forEach((wrap) => {
      const speed = parseFloat(wrap.dataset.scrollSpeed) || -25;
      const enter = parseFloat(wrap.dataset.enter) / 100 || 0.15;
      const leave = parseFloat(wrap.dataset.leave) / 100 || 0.55;

      gsap.to(wrap.querySelector(".marquee-text"), {
        xPercent: speed,
        ease: "none",
        scrollTrigger: {
          trigger: scrollContainer,
          start: "top top",
          end: "bottom bottom",
          scrub: true,
        },
      });

      // Fade marquee in/out
      ScrollTrigger.create({
        trigger: scrollContainer,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
        onUpdate: (self) => {
          const p = self.progress;
          const fadeRange = 0.04;
          let opacity = 0;

          if (p >= enter && p <= enter + fadeRange) {
            opacity = (p - enter) / fadeRange;
          } else if (p > enter + fadeRange && p < leave - fadeRange) {
            opacity = 1;
          } else if (p >= leave - fadeRange && p <= leave) {
            opacity = 1 - (p - (leave - fadeRange)) / fadeRange;
          }

          wrap.style.opacity = opacity;
        },
      });
    });
  }

  /* ═══════════════════════════════════════════════
     9. COUNTER ANIMATIONS (Bidirectional)
     ═══════════════════════════════════════════════ */
  function initCounters() {
    document.querySelectorAll(".stat-number").forEach((el) => {
      const target = parseFloat(el.dataset.value);
      const decimals = parseInt(el.dataset.decimals || "0");
      const suffix = el.nextElementSibling;

      ScrollTrigger.create({
        trigger: scrollContainer,
        start: "top top",
        end: "bottom bottom",
        scrub: true,
        onUpdate: (self) => {
          const statsEnter = 0.60;
          const statsLeave = 0.74;
          const p = self.progress;

          if (p >= statsEnter && p <= statsLeave) {
            const prog = Math.min(1, (p - statsEnter) / 0.06);
            const eased = 1 - Math.pow(1 - prog, 3); // ease-out
            const val = target * eased;
            el.textContent = decimals === 0
              ? Math.round(val)
              : val.toFixed(decimals);
          } else if (p < statsEnter) {
            el.textContent = "0";
          } else {
            el.textContent = decimals === 0
              ? Math.round(target)
              : target.toFixed(decimals);
          }
        },
      });
    });
  }

  /* ═══════════════════════════════════════════════
     10. WELDING SVG ANIMATION (Bidirectional)
     ═══════════════════════════════════════════════ */
  let weldingTotalLength = 0;
  let lastSparkTime = 0;

  function initWelding() {
    // Get the total path length of the text stroke
    // SVG text doesn't have getComputedTextLength for stroke animation,
    // so we use the dasharray value set in CSS
    weldingTotalLength = 3200; // tuned for "workmanwise" text

    const weldEnter = 0.78; // Starts much later
    const weldComplete = 0.94; // Stretches over more scroll area

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;

        if (p < weldEnter) {
          // Not yet — fully hidden
          weldingText.style.strokeDashoffset = weldingTotalLength;
          weldingTextBg.style.strokeDashoffset = weldingTotalLength;
          weldingFill.style.opacity = 0;
          return;
        }

        // Map scroll to welding progress
        const weldProgress = Math.min(1, (p - weldEnter) / (weldComplete - weldEnter));
        const eased = weldProgress; // linear for natural welding feel

        // Stroke draws
        const offset = weldingTotalLength * (1 - eased);
        weldingText.style.strokeDashoffset = offset;
        weldingTextBg.style.strokeDashoffset = offset * 0.95; // slightly ahead

        // Fill fades in at the end
        weldingFill.style.opacity = Math.max(0, (eased - 0.7) / 0.3);

        // Glow intensity ramps
        const glowIntensity = eased > 0.3 ? 1 : eased / 0.3;
        weldingText.setAttribute("filter",
          eased > 0.5 ? "url(#blue-glow-intense)" : "url(#blue-glow)");
        weldingText.style.strokeWidth = 1.5 + eased * 1.5;

        // Sparks
        if (eased > 0 && eased < 1) {
          const now = Date.now();
          if (now - lastSparkTime > 60) {
            spawnSparks(eased);
            lastSparkTime = now;
          }
        }
      },
    });
  }

  function spawnSparks(progress) {
    // Position sparks near the "welding tip"
    // We use the actual text bounds so the sparks closely track the letters
    const textNode = document.getElementById("welding-text");
    const rect = textNode.getBoundingClientRect();
    const x = rect.left + rect.width * progress;
    const y = rect.top + rect.height * 0.55;

    for (let i = 0; i < 3; i++) {
      const spark = document.createElement("div");
      spark.className = "spark";
      const angle = Math.random() * Math.PI * 2;
      const dist = 15 + Math.random() * 30;
      spark.style.setProperty("--sx", Math.cos(angle) * dist + "px");
      spark.style.setProperty("--sy", Math.sin(angle) * dist - 20 + "px");
      spark.style.left = (x - sparkContainer.getBoundingClientRect().left) + "px";
      spark.style.top = (y - sparkContainer.getBoundingClientRect().top) + "px";
      sparkContainer.appendChild(spark);

      // Clean up after animation
      setTimeout(() => spark.remove(), 600);
    }
  }

  /* ═══════════════════════════════════════════════
     11. CTA REVEAL (Bidirectional)
     ═══════════════════════════════════════════════ */
  function initCTAReveal() {
    const ctaEnter = 0.86;  // starts after welding is mostly done
    const ctaComplete = 0.95;

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;

        if (p < ctaEnter) {
          ctaContainer.style.transform = "translateY(100%)";
          ctaContainer.style.opacity = "0";
          return;
        }

        const ctaProgress = Math.min(1, (p - ctaEnter) / (ctaComplete - ctaEnter));
        const eased = 1 - Math.pow(1 - ctaProgress, 3); // ease-out cubic

        ctaContainer.style.transform = `translateY(${100 * (1 - eased)}%)`;
        ctaContainer.style.opacity = eased;
      },
    });
  }


  /* ═══════════════════════════════════════════════
     12. ANALYTICS EVENTS (Funnel Tracking)
     ═══════════════════════════════════════════════ */
  // Stub: swap console.log for your analytics provider (Plausible, GA4, etc.)
  function trackEvent(name, data) {
    console.log("[Workmanwise Analytics]", name, data || "");
    // Example Plausible: window.plausible && window.plausible(name, { props: data });
    // Example GA4:       window.gtag && window.gtag('event', name, data);
  }

  function initAnalytics() {
    const milestones = [
      { pct: 0.25, name: "scroll_25", fired: false },
      { pct: 0.50, name: "scroll_50", fired: false },
      { pct: 0.75, name: "scroll_75", fired: false },
      { pct: 0.74, name: "welding_start", fired: false },
      { pct: 0.86, name: "cta_visible", fired: false },
    ];

    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      onUpdate: (self) => {
        milestones.forEach((m) => {
          if (!m.fired && self.progress >= m.pct) {
            m.fired = true;
            trackEvent(m.name, { progress: self.progress.toFixed(2) });
          }
        });
      },
    });

    // CTA button click
    const ctaBtn = document.getElementById("cta-button");
    if (ctaBtn) {
      ctaBtn.addEventListener("click", () => trackEvent("cta_click"));
    }
  }

  async function init() {
    gsap.registerPlugin(ScrollTrigger);

    // ── Reduced-motion: skip the entire scroll experience ──
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      loader.classList.add("hidden"); // hide loader immediately
      // CSS already handles layout; just fire a tracking event
      trackEvent("reduced_motion_fallback");
      return;
    }

    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    // Load first 10 frames (blocking — enough to start rendering)
    await preloadFirstBatch();

    // Draw first frame
    drawFrame(0);

    // Hide loader
    loader.classList.add("hidden");

    // Init Lenis
    initLenis();

    // Init all scroll systems
    initHeroTransition();
    initFrameScroll();
    setupSections();
    initDarkOverlay();
    initMarquee();
    initCounters();
    initWelding();
    initCTAReveal();
    initAnalytics();

    // Phase 2: load remaining 290 frames in background (no await)
    preloadRemaining();
  }

  // Go
  init();
})();
