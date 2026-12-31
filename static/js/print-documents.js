(() => {
  const toggle = document.getElementById("bb-toggle");
  const bbFolderRow = document.getElementById("bb-folder-row");
  const bbBrowseBtn = document.getElementById("bb-browse-btn");
  const rescanBtn = document.getElementById("rescan-bb-btn");
  const browseButtons = document.querySelectorAll("[data-browse-folder]");

  const setBBVisible = (checked) => {
    const hidden = !checked;
    if (bbFolderRow) bbFolderRow.classList.toggle("hidden", hidden);
    if (bbBrowseBtn) bbBrowseBtn.classList.toggle("hidden", hidden);
    if (rescanBtn) rescanBtn.classList.toggle("hidden", hidden);
  };

  if (toggle) {
    toggle.addEventListener("change", () => setBBVisible(toggle.checked));
    setBBVisible(toggle.checked);
  }

  browseButtons.forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetId = btn.dataset.browseFolder;
      const browseUrl = btn.dataset.browseUrl;
      const target = document.getElementById(targetId);
      if (!target || !browseUrl) return;
      const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
      try {
        const resp = await fetch(browseUrl, {
          method: "POST",
          headers: {
            "X-CSRFToken": csrfInput ? csrfInput.value : "",
            Accept: "application/json",
          },
        });
        if (!resp.ok) return;
        const data = await resp.json();
        if (data && data.path) {
          target.value = data.path;
          target.dispatchEvent(new Event("input", { bubbles: true }));
        }
      } catch (err) {
        // Dialog cancelled or failed: keep current value.
      }
    });
  });

  const hxError = document.getElementById("print-po-htmx-error");
  const skeleton = document.getElementById("print-po-skeleton");
  const results = document.getElementById("print-documents-results");
  const form = document.querySelector('form[hx-post]');
  if (form) {
    form.addEventListener("htmx:beforeRequest", () => {
      if (hxError) hxError.classList.add("hidden");
      if (results) results.classList.add("hidden");
      if (skeleton) skeleton.classList.remove("hidden");
    });
    form.addEventListener("htmx:afterRequest", () => {
      if (skeleton) skeleton.classList.add("hidden");
      if (results) results.classList.remove("hidden");
    });
  }
  if (hxError && form) {
    const showRequestError = () => {
      hxError.textContent = hxError.dataset.errorMsg ?? "";
      hxError.classList.remove("hidden");
    };
    document.body.addEventListener("htmx:sendError", showRequestError);
    document.body.addEventListener("htmx:timeout", showRequestError);
    document.body.addEventListener("htmx:responseError", () => {
      hxError.textContent = hxError.dataset.errorMsg ?? "";
      hxError.classList.remove("hidden");
    });
  }
})();
