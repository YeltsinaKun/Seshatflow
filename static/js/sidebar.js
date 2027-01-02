(() => {
  const sidebar = document.getElementById("app-sidebar");
  const toggle = document.querySelector("[data-sidebar-toggle]");
  const logoToggle = document.querySelector("[data-sidebar-logo-toggle]");
  if (!sidebar || !toggle || !logoToggle) return;

  const gettext = window.django?.gettext || ((message) => message);
  const root = document.documentElement;
  const storageKey = "tms-sidebar-collapsed";
  const setCollapsed = (collapsed, persist = true) => {
    root.classList.toggle("sidebar-collapsed", collapsed);
    toggle.setAttribute("aria-expanded", String(!collapsed));
    toggle.setAttribute(
      "aria-label",
      collapsed ? gettext("Expand sidebar") : gettext("Collapse sidebar"),
    );
    logoToggle.disabled = !collapsed;
    logoToggle.setAttribute("aria-label", collapsed ? gettext("Expand sidebar") : "Seshatflow");
    logoToggle.dataset.sidebarTooltip = collapsed ? gettext("Expand sidebar") : "Seshatflow";
    if (persist) {
      try {
        localStorage.setItem(storageKey, String(collapsed));
      } catch (error) {}
    }
  };

  setCollapsed(root.classList.contains("sidebar-collapsed"), false);
  toggle.addEventListener("click", () => {
    setCollapsed(!root.classList.contains("sidebar-collapsed"));
  });
  logoToggle.addEventListener("click", () => setCollapsed(false));
  sidebar.querySelectorAll("[data-sidebar-parent-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const parent = button.closest("[data-sidebar-parent]");
      if (!parent) return;

      if (root.classList.contains("sidebar-collapsed")) {
        setCollapsed(false);
        parent.dataset.open = "true";
      } else {
        parent.dataset.open = String(parent.dataset.open !== "true");
      }
      const isOpen = parent.dataset.open === "true";
      button.setAttribute("aria-expanded", String(isOpen));
      const submenu = parent.querySelector(".sidebar-submenu");
      submenu.classList.toggle("hidden", !isOpen);
      submenu.classList.toggle("flex", isOpen);
    });
  });
})();
