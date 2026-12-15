(function () {
  var KEY = "theme-preference";
  var stored = localStorage.getItem(KEY);
  var theme = stored === "light" || stored === "dark" || stored === "system" ? stored : "system";
  document.documentElement.setAttribute("data-theme", theme);
  document.documentElement.style.colorScheme = theme === "system" ? "" : theme;
})();
