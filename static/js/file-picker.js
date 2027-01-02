(() => {
  const inputSelector = "input[type='file'][data-file-picker-input]";

  const updateFileName = (input) => {
    const name = input.closest("[data-file-picker]")?.querySelector("[data-file-picker-name]");
    if (!name) return;

    const fileName = input.files?.[0]?.name ?? "";
    name.textContent = fileName || name.dataset.emptyText || "";
    name.title = fileName;
  };

  document.addEventListener("change", (event) => {
    const input = event.target;
    if (input instanceof HTMLInputElement && input.matches(inputSelector)) {
      updateFileName(input);
    }
  });

  document.addEventListener("reset", (event) => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) return;

    window.setTimeout(() => {
      if (event.defaultPrevented) return;
      form.querySelectorAll(inputSelector).forEach(updateFileName);
    }, 0);
  });
})();
