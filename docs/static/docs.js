(function () {
  const storageKey = "vsfs-docs-theme";
  const root = document.documentElement;
  const toggle = document.getElementById("theme-toggle");

  function preferredTheme() {
    const stored = localStorage.getItem(storageKey);
    if (stored === "light" || stored === "dark") {
      return stored;
    }
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(theme) {
    if (theme === "dark") {
      root.setAttribute("data-theme", "dark");
      if (toggle) toggle.textContent = "Light mode";
    } else {
      root.removeAttribute("data-theme");
      if (toggle) toggle.textContent = "Dark mode";
    }
    localStorage.setItem(storageKey, theme);
  }

  applyTheme(preferredTheme());

  if (toggle) {
    toggle.addEventListener("click", function () {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
    });
  }
})();
