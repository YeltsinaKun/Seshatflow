(() => {
  const storageKey = "tms-statement-return-state";
  const navigation = performance.getEntriesByType("navigation")[0];
  const isReload = navigation?.type === "reload";
  const statementLink = document.querySelector("[data-statement-nav]");
  const dateInput = document.querySelector("#statement-filter-form #statement-date");
  const query = new URLSearchParams(window.location.search);

  try {
    if (isReload) sessionStorage.removeItem(storageKey);
  } catch (error) {}

  if (!statementLink) return;

  if (dateInput) {
    if (isReload && query.has("date")) {
      window.location.replace(window.location.pathname);
      return;
    }

    if (query.get("return_to_statement") === "1") {
      window.history.replaceState(window.history.state, "", window.location.pathname);
      try {
        sessionStorage.removeItem(storageKey);
      } catch (error) {}
    }

    const saveStatementState = () => {
      const currentUrl = new URL(window.location.href);
      const exportUrl = document.querySelector("#statement-export a")?.href;
      const currentPage = document.querySelector('[aria-current="page"][href*="sheet="]')?.href;
      const exportParams = new URL(exportUrl || currentUrl.href).searchParams;
      const pageParams = new URL(currentPage || currentUrl.href).searchParams;
      const state = {
        date: dateInput.value,
        sort: document.getElementById("statement-sort")?.value || "asc",
        batch: exportParams.get("batch") || currentUrl.searchParams.get("batch"),
        sheet: pageParams.get("sheet") || currentUrl.searchParams.get("sheet") || "0",
      };
      try {
        sessionStorage.setItem(storageKey, JSON.stringify(state));
      } catch (error) {}
    };

    saveStatementState();
    document.addEventListener("htmx:afterSettle", saveStatementState);
    document.getElementById("app-sidebar")?.addEventListener("click", (event) => {
      if (event.target.closest("a[href]") && !event.target.closest("[data-statement-nav]")) {
        saveStatementState();
      }
    });
  } else {
    try {
      const state = JSON.parse(sessionStorage.getItem(storageKey) || "null");
      if (!state?.date) return;

      const target = new URL(statementLink.href, window.location.origin);
      target.searchParams.set("date", state.date);
      target.searchParams.set("sort", state.sort);
      if (state.batch) target.searchParams.set("batch", state.batch);
      if (state.sheet) target.searchParams.set("sheet", state.sheet);
      target.searchParams.set("return_to_statement", "1");
      statementLink.href = target.href;
    } catch (error) {}
  }
})();
