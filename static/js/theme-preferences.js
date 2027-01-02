(() => {
  const root = document.documentElement;
  const themeGroup = document.querySelector("[data-theme-toggle-group]");
  const themeButtons = [...document.querySelectorAll("[data-theme-toggle]")];
  const validThemes = new Set(["light", "dark"]);
  const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
  let themeMode = "system";

  try {
    const storedTheme = localStorage.getItem("tms-theme-mode");
    if (validThemes.has(storedTheme)) themeMode = storedTheme;
  } catch (error) {
    // Keep the system preference when browser storage is blocked.
  }

  const updateThemeToggle = () => {
    const resolvedTheme = themeMode === "system" ? (systemTheme.matches ? "dark" : "light") : themeMode;
    if (themeGroup) themeGroup.dataset.themeCurrent = resolvedTheme;
    themeButtons.forEach((button) => {
      const selected = button.dataset.themeToggle === resolvedTheme;
      button.setAttribute("aria-pressed", String(selected));
    });
  };

  root.dataset.theme = themeMode;
  updateThemeToggle();
  if (themeGroup) {
    requestAnimationFrame(() => themeGroup.classList.add("is-ready"));
  }

  themeButtons.forEach((button) => {
    button.addEventListener("click", () => {
      const selectedTheme = validThemes.has(button.dataset.themeToggle)
        ? button.dataset.themeToggle
        : "system";
      themeMode = selectedTheme;
      root.dataset.theme = selectedTheme;
      try {
        localStorage.setItem("tms-theme-mode", selectedTheme);
      } catch (error) {
        // Keep the selected theme for the current page when storage is blocked.
      }
      updateThemeToggle();
    });
  });

  const onSystemThemeChange = () => {
    if (themeMode === "system") updateThemeToggle();
  };
  if (typeof systemTheme.addEventListener === "function") {
    systemTheme.addEventListener("change", onSystemThemeChange);
  } else {
    systemTheme.addListener(onSystemThemeChange);
  }

  const menuRoot = document.querySelector("[data-language-menu-root]");
  const menuToggle = menuRoot?.querySelector("[data-language-menu-toggle]");
  const menu = menuRoot?.querySelector("[data-language-menu]");
  if (!menuRoot || !menuToggle || !menu) return;

  const setMenuOpen = (open) => {
    menu.classList.toggle("hidden", !open);
    menuToggle.setAttribute("aria-expanded", String(open));
  };

  menuToggle.addEventListener("click", () => {
    setMenuOpen(menuToggle.getAttribute("aria-expanded") !== "true");
  });

  document.addEventListener("pointerdown", (event) => {
    if (!menuRoot.contains(event.target)) setMenuOpen(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
      setMenuOpen(false);
      menuToggle.focus();
    }
  });
})();
