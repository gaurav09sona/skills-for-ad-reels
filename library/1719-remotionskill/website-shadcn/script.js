(function initTheme() {
  var KEY = "theme-preference";
  var ORDER = ["system", "light", "dark"];
  var btn = document.querySelector(".theme-toggle");
  if (!btn) return;
  function apply(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (theme === "system") document.documentElement.style.removeProperty("color-scheme");
    else document.documentElement.style.colorScheme = theme;
    btn.setAttribute("aria-label", "Theme: " + theme);
  }
  var stored = localStorage.getItem(KEY);
  var current = ORDER.includes(stored) ? stored : "system";
  apply(current);
  btn.addEventListener("click", function () {
    current = ORDER[(ORDER.indexOf(current) + 1) % ORDER.length];
    if (current === "system") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, current);
    apply(current);
  });
})();

document.querySelectorAll("[data-copy]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    var text = btn.dataset.copy || "";
    if (!text) return;
    await navigator.clipboard.writeText(text);
    var original = btn.textContent;
    btn.textContent = "Copied";
    setTimeout(() => { btn.textContent = original; }, 1400);
  });
});

var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
if (!reduced) {
  var observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("visible");
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.14, rootMargin: "0px 0px -8% 0px" });
  document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));
} else {
  document.querySelectorAll(".reveal").forEach((el) => el.classList.add("visible"));
}

document.querySelectorAll(".video-card video").forEach((video) => {
  var card = video.closest(".video-card");
  card?.addEventListener("mouseenter", () => video.play().catch(() => {}));
  card?.addEventListener("mouseleave", () => { video.pause(); video.currentTime = 0; });
});

var dialog = document.getElementById("video-dialog");
var dialogVideo = document.getElementById("dialog-video");
var dialogTitle = document.getElementById("dialog-title");
var dialogClose = document.getElementById("dialog-close");
document.querySelectorAll("[data-video]").forEach((trigger) => {
  trigger.addEventListener("click", () => {
    if (!dialog || !dialogVideo) return;
    dialogVideo.src = trigger.dataset.video || "";
    if (dialogTitle) dialogTitle.textContent = trigger.dataset.title || "Launch video";
    dialog.showModal();
    dialogVideo.play().catch(() => {});
  });
});
function closeDialog() {
  if (!dialog || !dialogVideo) return;
  dialogVideo.pause();
  dialogVideo.removeAttribute("src");
  dialogVideo.load();
  dialog.close();
}
dialogClose?.addEventListener("click", closeDialog);
dialog?.addEventListener("click", (event) => { if (event.target === dialog) closeDialog(); });
