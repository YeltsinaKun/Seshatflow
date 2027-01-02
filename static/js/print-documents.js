(() => {
  const bbToggle = document.getElementById("bb-toggle");
  const bbFolderRow = document.getElementById("bb-folder-row");
  const rescanButton = document.getElementById("rescan-bb-btn");

  const setBBVisible = (visible) => {
    if (bbFolderRow) bbFolderRow.classList.toggle("hidden", !visible);
    if (rescanButton) rescanButton.classList.toggle("hidden", !visible);
  };

  if (bbToggle) {
    bbToggle.addEventListener("change", () => setBBVisible(bbToggle.checked));
    setBBVisible(bbToggle.checked);
  }

  document.querySelectorAll("[data-browse-folder]").forEach((button) => {
    button.addEventListener("click", async () => {
      const target = document.getElementById(button.dataset.browseFolder);
      const browseUrl = button.dataset.browseUrl;
      if (!target || !browseUrl) return;
      const csrfToken = document.querySelector("[name=csrfmiddlewaretoken]")?.value ?? "";
      try {
        const response = await fetch(browseUrl, {
          method: "POST",
          headers: { "X-CSRFToken": csrfToken, Accept: "application/json" },
        });
        if (!response.ok) return;
        const data = await response.json();
        if (data?.path) {
          target.value = data.path;
          target.dispatchEvent(new Event("input", { bubbles: true }));
        }
      } catch {
        // Dialog cancellation keeps the current folder path.
      }
    });
  });

  const requestError = document.getElementById("print-po-htmx-error");
  const skeleton = document.getElementById("print-po-skeleton");
  const results = document.getElementById("print-documents-results");
  const searchForm = document.querySelector("form[hx-post]");

  if (searchForm) {
    searchForm.addEventListener("htmx:beforeRequest", () => {
      requestError?.classList.add("hidden");
      results?.classList.add("hidden");
      skeleton?.classList.remove("hidden");
    });
    searchForm.addEventListener("htmx:afterRequest", () => {
      skeleton?.classList.add("hidden");
      results?.classList.remove("hidden");
    });
  }

  if (requestError && searchForm) {
    const showRequestError = () => {
      requestError.textContent = requestError.dataset.errorMsg ?? "";
      requestError.classList.remove("hidden");
    };
    document.body.addEventListener("htmx:sendError", showRequestError);
    document.body.addEventListener("htmx:timeout", showRequestError);
    document.body.addEventListener("htmx:responseError", showRequestError);
  }
})();
