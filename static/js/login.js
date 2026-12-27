(() => {
  const form = document.querySelector("[data-login-form]");
  if (!form) return;

  const gettext = window.django?.gettext || ((message) => message);
  const fields = [...form.querySelectorAll("[data-clearable]")];
  const updateClearButtons = () => {
    fields.forEach((field) => {
      const button = form.querySelector(`[data-clear-input="${field.id}"]`);
      if (button) button.classList.toggle("hidden", !field.value);
    });
  };
  const setPasswordVisibility = (visible) => {
    const password = form.querySelector("#id_password");
    const toggle = form.querySelector("[data-password-toggle]");
    password.type = visible ? "text" : "password";
    toggle.setAttribute("aria-pressed", String(visible));
    const label = visible ? gettext("Hide password") : gettext("Show password");
    toggle.setAttribute("aria-label", label);
    toggle.title = label;
    toggle.querySelector("[data-eye-show]").classList.toggle("hidden", visible);
    toggle.querySelector("[data-eye-hide]").classList.toggle("hidden", !visible);
  };
  const clearFields = () => {
    fields.forEach((field) => {
      field.value = "";
    });
    setPasswordVisibility(false);
    updateClearButtons();
  };

  fields.forEach((field) => {
    field.addEventListener("input", updateClearButtons);
    const button = form.querySelector(`[data-clear-input="${field.id}"]`);
    button?.addEventListener("click", () => {
      field.value = "";
      field.dispatchEvent(new Event("input", { bubbles: true }));
      field.focus();
      if (field.id === "id_password") setPasswordVisibility(false);
    });
  });

  const toggle = form.querySelector("[data-password-toggle]");
  toggle?.addEventListener("click", () => {
    setPasswordVisibility(form.querySelector("#id_password").type === "password");
  });

  window.addEventListener("pageshow", clearFields);
  clearFields();
})();
