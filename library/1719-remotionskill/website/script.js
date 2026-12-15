// Theme: system → light → dark → system
(function initTheme() {
  var KEY = "theme-preference";
  var ORDER = ["system", "light", "dark"];
  var btn = document.querySelector(".theme-toggle");
  if (!btn) return;

  function apply(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (theme === "system") {
      document.documentElement.style.removeProperty("color-scheme");
    } else {
      document.documentElement.style.colorScheme = theme;
    }
    var label = theme.charAt(0).toUpperCase() + theme.slice(1);
    btn.setAttribute("aria-label", "Theme: " + theme);
    btn.setAttribute("title", "Theme: " + label + " (click to change)");
  }

  var stored = localStorage.getItem(KEY);
  var current = ORDER.includes(stored) ? stored : "system";
  apply(current);

  btn.addEventListener("click", function () {
    var idx = ORDER.indexOf(current);
    current = ORDER[(idx + 1) % ORDER.length];
    if (current === "system") {
      localStorage.removeItem(KEY);
    } else {
      localStorage.setItem(KEY, current);
    }
    apply(current);
  });

  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function () {
    if (current === "system") apply("system");
  });
})();

document.querySelectorAll('[data-copy], .copy-btn').forEach((btn) => {
  btn.addEventListener('click', async () => {
    const text = btn.dataset.copy || '';
    if (!text) return;
    await navigator.clipboard.writeText(text);
    const orig = btn.textContent;
    btn.textContent = 'Copied';
    btn.classList.add('copied');
    setTimeout(() => {
      btn.textContent = orig;
      btn.classList.remove('copied');
    }, 1800);
  });
});

const toggle = document.querySelector('.nav-toggle');
const links = document.querySelector('.nav-links');
if (toggle && links) {
  toggle.addEventListener('click', () => links.classList.toggle('open'));
}

const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!reduced) {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12, rootMargin: '0px 0px -8% 0px' }
  );

  document.querySelectorAll('.reveal').forEach((el) => observer.observe(el));
} else {
  document.querySelectorAll('.reveal').forEach((el) => el.classList.add('visible'));
}

// Subtle nav link underline on scroll (Linear-like)
const navAnchors = document.querySelectorAll('.nav-links a');
const sections = [...navAnchors].map((a) => document.querySelector(a.getAttribute('href'))).filter(Boolean);

if (sections.length && !reduced) {
  const sectionObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const id = entry.target.id;
        navAnchors.forEach((a) => {
          a.classList.toggle('active', a.getAttribute('href') === `#${id}`);
        });
      });
    },
    { threshold: 0.35, rootMargin: '-20% 0px -55% 0px' }
  );
  sections.forEach((s) => sectionObserver.observe(s));
}

// Hero video: autoplay when scrolled into view (muted for browser policy)
const heroVideo = document.getElementById('hero-video');
const filmSection = document.getElementById('film');

if (heroVideo && filmSection) {
  const loadHero = () => {
    if (!heroVideo.src && heroVideo.querySelector('source')) {
      heroVideo.src = heroVideo.querySelector('source').src;
    }
  };

  const filmObserver = new IntersectionObserver(
    ([entry]) => {
      if (entry.isIntersecting) {
        loadHero();
        heroVideo.play().catch(() => {});
      } else {
        heroVideo.pause();
      }
    },
    { threshold: 0.45 }
  );
  filmObserver.observe(filmSection);

  heroVideo.addEventListener('click', () => {
    if (heroVideo.muted) {
      heroVideo.muted = false;
      heroVideo.play().catch(() => {});
    }
  });
}

// Gallery: lazy-load sources, play active card video
const galleryVideos = document.querySelectorAll('.gallery-video');

galleryVideos.forEach((video) => {
  const src = video.dataset.src;
  if (!src) return;

  const card = video.closest('.gallery-card');
  const observer = new IntersectionObserver(
    ([entry]) => {
      if (entry.isIntersecting) {
        if (!video.src) video.src = src;
        document.querySelectorAll('.gallery-card').forEach((c) => c.classList.remove('is-active'));
        card?.classList.add('is-active');
        galleryVideos.forEach((v) => { if (v !== video) v.pause(); });
        video.play().catch(() => {});
      }
    },
    { root: document.getElementById('gallery-track'), threshold: 0.6 }
  );
  if (card) observer.observe(card);

  card?.addEventListener('click', () => {
    video.muted = false;
    video.play().catch(() => {});
  });
});
