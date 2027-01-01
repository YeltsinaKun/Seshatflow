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

  const initializePoFilters = () => {
    const filterPanel = document.querySelector("[data-po-filters]");
    const tbody = document.querySelector("[data-po-rows]");
    const downloadForm = document.querySelector("[data-po-download]");
    if (
      !filterPanel ||
      !tbody ||
      !downloadForm ||
      downloadForm.dataset.filtersInitialized === "true"
    ) {
      return;
    }
    downloadForm.dataset.filtersInitialized = "true";

    const rows = Array.from(tbody.querySelectorAll("[data-po-row]"));
    const emptyRow = tbody.querySelector("[data-empty-row]");
    const districtOptions = new Map();
    const sheetOptions = new Map();
    const unknownLabel =
      filterPanel.querySelector("[data-unknown-district-label]")?.textContent.trim() ?? "";

    rows.forEach((row) => {
      const districtKey = row.dataset.districtKey;
      if (!districtOptions.has(districtKey)) {
        districtOptions.set(districtKey, {
          key: districtKey,
          label: row.dataset.districtLabel || unknownLabel,
          order: Number(row.dataset.districtOrder),
          count: 0,
        });
      }
      districtOptions.get(districtKey).count += 1;
      if (!sheetOptions.has(row.dataset.sheet)) {
        sheetOptions.set(row.dataset.sheet, { key: row.dataset.sheet, count: 0 });
      }
      sheetOptions.get(row.dataset.sheet).count += 1;
    });

    const makeOption = (type, option) => {
      const label = document.createElement("label");
      label.className = "flex items-center gap-2 rounded-md px-2 py-1.5 text-sm text-slate-700 hover:bg-slate-50";
      label.dataset.filterOptionRow = type;
      label.dataset.filterOptionKey = option.key;
      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.className = "checkbox";
      checkbox.checked = true;
      checkbox.dataset.filterOption = type;
      checkbox.value = option.key;
      const text = document.createElement("span");
      text.className = "min-w-0 flex-1 truncate";
      text.textContent =
        type === "district" && option.label ? option.label : option.label || option.key;
      text.dataset.optionText = "";
      const count = document.createElement("span");
      count.className = "font-data tabular-nums text-xs text-slate-500";
      count.dataset.optionCount = "";
      label.append(checkbox, text, count);
      return label;
    };

    const districtTarget = filterPanel.querySelector('[data-filter-options="district"]');
    const sheetTarget = filterPanel.querySelector('[data-filter-options="sheet"]');
    Array.from(districtOptions.values())
      .sort((left, right) => left.order - right.order)
      .forEach((option) => districtTarget.append(makeOption("district", option)));
    Array.from(sheetOptions.values()).forEach((option) => {
      option.label = option.key;
      sheetTarget.append(makeOption("sheet", option));
    });

    const optionCheckboxes = (type) =>
      Array.from(filterPanel.querySelectorAll(`[data-filter-option="${type}"]`));
    const getSelection = (type) => {
      const options = optionCheckboxes(type);
      const selected = new Set(options.filter((option) => option.checked).map((option) => option.value));
      const filtered = selected.size > 0 && selected.size < options.length;
      return { options, selected, filtered };
    };
    let downloadAttempted = false;

    const updateAllState = (type, selection) => {
      const all = filterPanel.querySelector(`[data-filter-all="${type}"]`);
      if (!all) return;
      all.checked = selection.selected.size === selection.options.length;
      all.indeterminate =
        selection.selected.size > 0 && selection.selected.size < selection.options.length;
    };

    const syncSearchSettings = () => {
      const searchForm = document.querySelector('form[hx-post]');
      if (!searchForm) return;
      const duplex = downloadForm.querySelector('[data-export-toggle="duplex"]');
      const placeholder = downloadForm.querySelector('[data-export-toggle="placeholder"]');
      const orderMode = downloadForm.querySelector("[data-order-mode-value]")?.value ?? "file";
      const separators = downloadForm.querySelector("[data-district-separators]");
      const values = {
        duplex: duplex?.checked ? "on" : "off",
        placeholder: placeholder?.checked ? "on" : "off",
        "order-mode": orderMode,
        "district-separators": separators?.checked ? "on" : "off",
      };
      Object.entries(values).forEach(([key, value]) => {
        const state = searchForm.querySelector(`[data-export-state="${key}"]`);
        if (state) state.value = value;
      });
    };

    const updateSummary = (visibleRows, districtSelection, sheetSelection) => {
      const red = visibleRows.filter((row) => row.dataset.needsPo === "true").length;
      const found = visibleRows.filter((row) => row.dataset.status === "found").length;
      const chooseRows = visibleRows.filter((row) => row.dataset.status === "choose");
      const manual = visibleRows.filter((row) => row.dataset.status === "manual").length;
      const duplex = downloadForm.querySelector('[data-export-toggle="duplex"]')?.checked ?? false;
      const includePlaceholder =
        downloadForm.querySelector('[data-export-toggle="placeholder"]')?.checked ?? false;
      const groupByDistrict =
        downloadForm.querySelector("[data-order-mode-value]")?.value === "district";
      const insertSeparators =
        groupByDistrict &&
        (downloadForm.querySelector("[data-district-separators]")?.checked ?? false);
      let pages = 0;
      const districtsWithPages = new Set();

      visibleRows.forEach((row) => {
        let pageCount = 0;
        if (row.dataset.status === "found") {
          pageCount = Number(row.dataset.pageCount);
        } else if (row.dataset.status === "choose") {
          const choice = row.querySelector("select[name^='choice_']");
          const option = choice?.selectedOptions[0];
          if (choice?.value && option) pageCount = Number(option.dataset.pageCount);
        }
        if (pageCount > 0) {
          pages += pageCount + (duplex && pageCount % 2 === 1 ? 1 : 0);
          districtsWithPages.add(row.dataset.districtKey);
        }
        if (includePlaceholder && row.dataset.status === "manual" && row.dataset.needsPo === "true") {
          pages += 1 + Number(duplex);
          districtsWithPages.add(row.dataset.districtKey);
        }
      });
      if (insertSeparators) pages += districtsWithPages.size * (1 + Number(duplex));

      const setStat = (name, value) => {
        const target = document.querySelector(`[data-stat="${name}"]`);
        if (target) target.textContent = String(value);
      };
      setStat("red", red);
      setStat("found", found);
      setStat("choose", chooseRows.length);
      setStat("manual", manual);
      setStat("missing-po", manual);
      setStat("pages", pages);
      setStat("download-count", found + chooseRows.length);
      const missingCount = downloadForm.querySelector("[data-missing-count]");
      if (missingCount) missingCount.classList.toggle("hidden", manual === 0);

      const placeholderAllowed =
        includePlaceholder && visibleRows.some(
          (row) => row.dataset.status === "manual" && row.dataset.needsPo === "true",
        );
      const downloadButton = downloadForm.querySelector("[data-download-button]");
      if (downloadButton) downloadButton.disabled = found + chooseRows.length === 0 && !placeholderAllowed;

      const districtFilter = downloadForm.querySelector("[data-district-filter-active]");
      if (districtFilter) districtFilter.value = districtSelection.filtered ? "on" : "";
      const idContainer = downloadForm.querySelector("[data-delivery-filter-fields]");
      if (idContainer) {
        idContainer.replaceChildren();
        visibleRows.forEach((row) => {
          const input = document.createElement("input");
          input.type = "hidden";
          input.name = "delivery_id";
          input.value = row.dataset.delivery;
          idContainer.append(input);
        });
      }

      const districtSelectionText = filterPanel.querySelector('[data-filter-selection="district"]');
      if (districtSelectionText) {
        districtSelectionText.textContent = districtSelection.filtered
          ? `(${districtSelection.selected.size}/${districtSelection.options.length})`
          : "";
      }
      const sheetSelectionText = filterPanel.querySelector('[data-filter-selection="sheet"]');
      if (sheetSelectionText) {
        sheetSelectionText.textContent = sheetSelection.filtered
          ? `(${sheetSelection.selected.size}/${sheetSelection.options.length})`
          : "";
      }
      updateAllState("district", districtSelection);
      updateAllState("sheet", sheetSelection);
      syncSearchSettings();
    };

    const applyFilters = () => {
      const districtSelection = getSelection("district");
      const sheetSelection = getSelection("sheet");
      const visibleRows = rows.filter((row) => {
        const districtMatch =
          !districtSelection.filtered || districtSelection.selected.has(row.dataset.districtKey);
        const sheetMatch =
          !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet);
        const visible = districtMatch && sheetMatch;
        row.classList.toggle("hidden", !visible);
        return visible;
      });

      const groupByDistrict =
        downloadForm.querySelector("[data-order-mode-value]")?.value === "district";
      const orderedRows = [...rows].sort((left, right) => {
        if (!groupByDistrict) return Number(left.dataset.index) - Number(right.dataset.index);
        const leftUnknown = left.dataset.districtKey === "__unknown_district__";
        const rightUnknown = right.dataset.districtKey === "__unknown_district__";
        return (
          Number(leftUnknown) - Number(rightUnknown) ||
          Number(left.dataset.districtOrder) - Number(right.dataset.districtOrder) ||
          Number(left.dataset.index) - Number(right.dataset.index)
        );
      });
      orderedRows.forEach((row) => tbody.insertBefore(row, emptyRow));
      if (emptyRow) emptyRow.classList.toggle("hidden", visibleRows.length > 0);

      const sheetCounts = new Map();
      rows
        .filter(
          (row) =>
            !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet),
        )
        .forEach((row) => {
          sheetCounts.set(
            row.dataset.districtKey,
            (sheetCounts.get(row.dataset.districtKey) ?? 0) + 1,
          );
        });
      districtTarget.querySelectorAll("[data-filter-option-row]").forEach((item) => {
        const count = item.querySelector("[data-option-count]");
        if (count) count.textContent = String(sheetCounts.get(item.dataset.filterOptionKey) ?? 0);
      });

      const search = filterPanel.querySelector("[data-district-search]");
      const query = search?.value.trim().toLocaleLowerCase() ?? "";
      districtTarget.querySelectorAll("[data-filter-option-row]").forEach((item) => {
        const text = item.querySelector("[data-option-text]")?.textContent.toLocaleLowerCase() ?? "";
        item.classList.toggle("hidden", !text.includes(query));
      });
      updateSummary(visibleRows, districtSelection, sheetSelection);
      const missingChoice = visibleRows.some(
        (row) =>
          row.dataset.status === "choose" &&
          !row.querySelector("select[name^='choice_']")?.value,
      );
      const error = downloadForm.querySelector("[data-download-error]");
      if (error) error.classList.toggle("hidden", !downloadAttempted || !missingChoice);
    };

    filterPanel.querySelectorAll("[data-filter-option]").forEach((checkbox) => {
      checkbox.addEventListener("change", applyFilters);
    });
    filterPanel.querySelectorAll("[data-filter-all]").forEach((checkbox) => {
      checkbox.addEventListener("change", () => {
        optionCheckboxes(checkbox.dataset.filterAll).forEach((option) => {
          option.checked = checkbox.checked;
        });
        applyFilters();
      });
    });
    filterPanel.querySelector("[data-district-search]")?.addEventListener("input", applyFilters);
    filterPanel.querySelector("[data-clear-filters]")?.addEventListener("click", () => {
      filterPanel.querySelectorAll("[data-filter-option]").forEach((option) => {
        option.checked = true;
      });
      const search = filterPanel.querySelector("[data-district-search]");
      if (search) search.value = "";
      applyFilters();
    });

    downloadForm.querySelectorAll("[data-order-mode]").forEach((button) => {
      button.addEventListener("click", () => {
        const mode = button.dataset.orderMode;
        downloadForm.querySelector("[data-order-mode-value]").value = mode;
        downloadForm.querySelectorAll("[data-order-mode]").forEach((item) => {
          const selected = item === button;
          item.setAttribute("aria-pressed", String(selected));
          item.classList.toggle("btn-primary", selected);
          item.classList.toggle("btn-secondary", !selected);
        });
        const separator = downloadForm.querySelector("[data-district-separators]");
        const separatorControl = downloadForm.querySelector("[data-separator-control]");
        if (separator) {
          separator.disabled = mode !== "district";
          if (mode !== "district") separator.checked = false;
        }
        if (separatorControl) separatorControl.classList.toggle("opacity-50", mode !== "district");
        applyFilters();
      });
    });
    downloadForm.querySelectorAll("[data-export-toggle], [data-district-separators]").forEach(
      (input) => input.addEventListener("change", applyFilters),
    );
    downloadForm.querySelectorAll("select[name^='choice_']").forEach((select) => {
      select.addEventListener("change", applyFilters);
    });
    downloadForm.addEventListener("submit", (event) => {
      downloadAttempted = true;
      const missingChoice = rows.some(
        (row) =>
          !row.classList.contains("hidden") &&
          row.dataset.status === "choose" &&
          !row.querySelector("select[name^='choice_']")?.value,
      );
      const error = downloadForm.querySelector("[data-download-error]");
      if (missingChoice) {
        event.preventDefault();
        if (error) error.classList.remove("hidden");
      } else if (error) {
        error.classList.add("hidden");
      }
    });

    applyFilters();
  };

  document.addEventListener("click", (event) => {
    document.querySelectorAll("[data-filter-menu][open]").forEach((menu) => {
      if (!menu.contains(event.target)) menu.removeAttribute("open");
    });
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      document.querySelectorAll("[data-filter-menu][open]").forEach((menu) => {
        menu.removeAttribute("open");
      });
    }
  });
  document.addEventListener("htmx:afterSwap", (event) => {
    if (event.detail?.target?.id === "print-documents-results") initializePoFilters();
  });
  initializePoFilters();
})();
