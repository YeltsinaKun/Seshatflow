(() => {
  const replaceTemplate = (template, replacements) =>
    Object.entries(replacements).reduce(
      (value, [key, replacement]) => value.replaceAll(`__${key}__`, replacement),
      template,
    );

  function getSelection(filterPanel, type) {
    const options = Array.from(filterPanel.querySelectorAll(`[data-filter-option="${type}"]`));
    const selected = new Set(options.filter((option) => option.checked).map((option) => option.value));
    return {
      options,
      selected,
      filtered: selected.size > 0 && selected.size < options.length,
    };
  }

  function makeFilterOption(type, option) {
    const label = document.createElement("label");
    label.className =
      "flex items-center gap-2 rounded-md px-2 py-1.5 text-sm text-slate-700 hover:bg-slate-50";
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
    text.textContent = option.label || option.key;
    text.dataset.optionText = "";
    label.append(checkbox, text);

    if (type === "district") {
      const downloaded = document.createElement("span");
      downloaded.className = "hidden text-xs text-emerald-700";
      downloaded.dataset.downloadedMarker = "";
      label.append(downloaded);
    }

    const count = document.createElement("span");
    count.className = "font-data tabular-nums text-xs text-slate-500";
    count.dataset.optionCount = "";
    label.append(count);
    return label;
  }

  function collectFilterOptions(rows, unknownLabel) {
    const districts = new Map();
    const sheets = new Map();
    rows.forEach((row) => {
      const districtKey = row.dataset.districtKey;
      if (!districts.has(districtKey)) {
        districts.set(districtKey, {
          key: districtKey,
          label: row.dataset.districtLabel || unknownLabel,
          order: Number(row.dataset.districtOrder),
          count: 0,
        });
      }
      districts.get(districtKey).count += 1;

      const sheet = row.dataset.sheet;
      if (!sheets.has(sheet)) sheets.set(sheet, { key: sheet, label: sheet, count: 0 });
      sheets.get(sheet).count += 1;
    });
    return { districts, sheets };
  }

  function initializeFilterOptions(filterPanel, rows, unknownLabel) {
    const options = collectFilterOptions(rows, unknownLabel);
    const districtTarget = filterPanel.querySelector('[data-filter-options="district"]');
    const sheetTarget = filterPanel.querySelector('[data-filter-options="sheet"]');
    Array.from(options.districts.values())
      .sort((left, right) => left.order - right.order)
      .forEach((option) => districtTarget.append(makeFilterOption("district", option)));
    options.sheets.forEach((option) => sheetTarget.append(makeFilterOption("sheet", option)));
    return { ...options, districtTarget };
  }

  function prepareCopyButtons(rows, labels) {
    rows.forEach((row) => {
      const poCell = row.querySelector("[data-po-raw]");
      const original = poCell?.querySelector("[data-po-original]");
      const copyButton = poCell?.querySelector("[data-copy-po]");
      const suffix = copyButton?.querySelector("[data-po-suffix]");
      if (!poCell || !original || !copyButton || !suffix) return;

      const numberGroups = poCell.dataset.poRaw.match(/\d+/g);
      const lastNumberGroup = numberGroups?.[numberGroups.length - 1];
      if (!lastNumberGroup) return;

      suffix.textContent = lastNumberGroup;
      original.hidden = true;
      copyButton.classList.remove("hidden");
      copyButton.setAttribute("aria-label", `${labels.copyLabel ?? ""}: ${lastNumberGroup}`);

      let feedbackTimer = 0;
      copyButton.addEventListener("click", async () => {
        const feedback = poCell.querySelector("[data-copy-feedback]");
        if (!feedback) return;
        try {
          await navigator.clipboard.writeText(lastNumberGroup);
          feedback.textContent = labels.copiedLabel ?? "";
        } catch {
          feedback.textContent = labels.copyErrorLabel ?? "";
        }
        feedback.classList.remove("hidden");
        window.clearTimeout(feedbackTimer);
        feedbackTimer = window.setTimeout(() => {
          feedback.textContent = "";
          feedback.classList.add("hidden");
        }, 2000);
      });
    });
  }

  function createFilterState(downloadForm, filterPanel, filterOptions) {
    const rows = Array.from(downloadForm.querySelectorAll("[data-po-row]"));
    const toolbar = downloadForm.querySelector("[data-po-toolbar]");
    const emptyRow = downloadForm.querySelector("[data-empty-row]");
    const viewingSummary = toolbar.querySelector("[data-viewing-summary]");
    const districtHeaders = new Map();
    const labels = toolbar.querySelector("[data-copy-label]")?.dataset ?? {};
    const downloadButton = toolbar.querySelector("[data-download-button]");
    const uiError = toolbar.querySelector("[data-po-ui-error]");
    const downloadError = toolbar.querySelector("[data-download-error]");
    const unknownLabel =
      filterPanel.querySelector("[data-unknown-district-label]")?.textContent.trim() ?? "";
    const downloadedTimeTemplate =
      toolbar.querySelector("[data-downloaded-time-template]")?.textContent.trim() ?? "";
    const folderPath = downloadForm.querySelector('[name="folder_path"]')?.value ?? "";
    const storageKey = `po-downloaded-districts:${folderPath}`;
    let downloadedDistricts = {};

    try {
      const stored = sessionStorage.getItem(storageKey);
      if (stored) {
        const parsed = JSON.parse(stored);
        if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
          throw new TypeError("Downloaded district markers are not an object.");
        }
        downloadedDistricts = parsed;
      }
    } catch {
      uiError.textContent =
        toolbar.querySelector("[data-storage-error-label]")?.textContent.trim() ?? "";
      uiError.classList.remove("hidden");
    }

    return {
      downloadForm,
      filterPanel,
      filterOptions,
      rows,
      emptyRow,
      toolbar,
      viewingSummary,
      viewingTemplate: viewingSummary?.textContent.trim() ?? "",
      districtHeaders,
      labels,
      downloadButton,
      uiError,
      downloadError,
      unknownLabel,
      downloadedTimeTemplate,
      storageKey,
      downloadedDistricts,
      statusFilter: null,
      downloadAttempted: false,
    };
  }

  function getBaseRows(state) {
    const districtSelection = getSelection(state.filterPanel, "district");
    const sheetSelection = getSelection(state.filterPanel, "sheet");
    const rows = state.rows.filter((row) => {
      const districtMatches =
        !districtSelection.filtered || districtSelection.selected.has(row.dataset.districtKey);
      const sheetMatches =
        !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet);
      return districtMatches && sheetMatches;
    });
    return { rows, districtSelection, sheetSelection };
  }

  function getViewRows(state, baseRows) {
    const query = state.filterPanel.querySelector("[data-po-search]")?.value.trim().toLocaleLowerCase() ?? "";
    return baseRows.filter((row) => {
      const matchesStatus = !state.statusFilter || row.dataset.status === state.statusFilter;
      const delivery = row.dataset.delivery.toLocaleLowerCase();
      const poRaw = row.querySelector("[data-po-raw]")?.dataset.poRaw.toLocaleLowerCase() ?? "";
      const street = row.dataset.street.toLocaleLowerCase();
      return (
        matchesStatus &&
        (!query || delivery.includes(query) || poRaw.includes(query) || street.includes(query))
      );
    });
  }

  function setAllCheckbox(filterPanel, type, selection) {
    const all = filterPanel.querySelector(`[data-filter-all="${type}"]`);
    if (!all) return;
    all.checked = selection.selected.size === selection.options.length;
    all.indeterminate =
      selection.selected.size > 0 && selection.selected.size < selection.options.length;
  }

  function syncSearchSettings(downloadForm) {
    const searchForm = document.querySelector("form[hx-post]");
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
  }

  function updateSummary(state, baseRows, viewRows, districtSelection, sheetSelection) {
    const found = baseRows.filter((row) => row.dataset.status === "found").length;
    const choose = baseRows.filter((row) => row.dataset.status === "choose").length;
    const manual = baseRows.filter((row) => row.dataset.status === "manual").length;
    const duplex = state.downloadForm.querySelector('[data-export-toggle="duplex"]')?.checked ?? false;
    const includePlaceholder =
      state.downloadForm.querySelector('[data-export-toggle="placeholder"]')?.checked ?? false;
    const grouped = state.downloadForm.querySelector("[data-order-mode-value]")?.value === "district";
    const separators =
      grouped && (state.downloadForm.querySelector("[data-district-separators]")?.checked ?? false);
    let pages = 0;
    const districtsWithPages = new Set();

    baseRows.forEach((row) => {
      let pageCount = 0;
      if (row.dataset.status === "found") {
        pageCount = Number(row.dataset.pageCount);
      } else if (row.dataset.status === "choose") {
        const choice = row.querySelector("select[name^='choice_']");
        const selectedOption = choice?.selectedOptions[0];
        if (choice?.value && selectedOption) pageCount = Number(selectedOption.dataset.pageCount);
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
    if (separators) pages += districtsWithPages.size * (1 + Number(duplex));

    const values = {
      all: baseRows.length,
      found,
      choose,
      manual,
      matched: found + choose,
      "missing-po": manual,
      pages,
    };
    Object.entries(values).forEach(([name, value]) => {
      const target = state.toolbar.querySelector(`[data-stat="${name}"]`);
      if (target) target.textContent = String(value);
    });

    const rowCount = state.toolbar.querySelector("[data-visible-row-count]");
    if (rowCount) {
      const countAttribute = viewRows.length === 1 ? "countOne" : "countMany";
      rowCount.textContent = replaceTemplate(rowCount.dataset[countAttribute] ?? "", {
        COUNT: String(viewRows.length),
      });
    }

    const isViewFiltered =
      Boolean(state.statusFilter) ||
      Boolean(state.filterPanel.querySelector("[data-po-search]")?.value.trim());
    if (state.viewingSummary) {
      state.viewingSummary.classList.toggle("hidden", !isViewFiltered);
      if (isViewFiltered) {
        state.viewingSummary.textContent = replaceTemplate(state.viewingTemplate, {
          VISIBLE: String(viewRows.length),
          TOTAL: String(baseRows.length),
          PDF: String(found + choose),
        });
      }
    }

    const districtFilter = state.downloadForm.querySelector("[data-district-filter-active]");
    if (districtFilter) districtFilter.value = districtSelection.filtered ? "on" : "";
    const deliveryFields = state.downloadForm.querySelector("[data-delivery-filter-fields]");
    deliveryFields?.replaceChildren();
    baseRows.forEach((row) => {
      const input = document.createElement("input");
      input.type = "hidden";
      input.name = "delivery_id";
      input.value = row.dataset.delivery;
      deliveryFields?.append(input);
    });

    const districtText = state.filterPanel.querySelector('[data-filter-selection="district"]');
    if (districtText) {
      districtText.textContent = districtSelection.filtered
        ? `(${districtSelection.selected.size}/${districtSelection.options.length})`
        : "";
    }
    const sheetText = state.filterPanel.querySelector('[data-filter-selection="sheet"]');
    if (sheetText) {
      sheetText.textContent = sheetSelection.filtered
        ? `(${sheetSelection.selected.size}/${sheetSelection.options.length})`
        : "";
    }
    setAllCheckbox(state.filterPanel, "district", districtSelection);
    setAllCheckbox(state.filterPanel, "sheet", sheetSelection);
    syncSearchSettings(state.downloadForm);
  }

  function renderRows(state, viewRows) {
    const tableBody = state.downloadForm.querySelector("[data-po-rows]");
    const viewSet = new Set(viewRows);
    const grouped = state.downloadForm.querySelector("[data-order-mode-value]")?.value === "district";
    const orderedRows = [...state.rows].sort((left, right) => {
      if (!grouped) return Number(left.dataset.index) - Number(right.dataset.index);
      const leftUnknown = left.dataset.districtKey === "__unknown_district__";
      const rightUnknown = right.dataset.districtKey === "__unknown_district__";
      return (
        Number(leftUnknown) - Number(rightUnknown) ||
        Number(left.dataset.districtOrder) - Number(right.dataset.districtOrder) ||
        Number(left.dataset.index) - Number(right.dataset.index)
      );
    });
    const countByDistrict = new Map();
    viewRows.forEach((row) => {
      countByDistrict.set(
        row.dataset.districtKey,
        (countByDistrict.get(row.dataset.districtKey) ?? 0) + 1,
      );
    });

    const headerLabels = state.toolbar.querySelector("[data-district-header-template]")?.dataset ?? {};
    const headingFor = (districtKey, label) => {
      if (!state.districtHeaders.has(districtKey)) {
        const heading = document.createElement("tr");
        heading.className = "border-y border-slate-200 bg-slate-100 text-sm font-bold text-slate-900";
        heading.dataset.districtHeading = districtKey;
        const cell = document.createElement("th");
        cell.colSpan = Number(state.emptyRow?.firstElementChild?.colSpan ?? 7);
        cell.scope = "rowgroup";
        cell.className = "px-3 py-2.5 text-left";
        heading.append(cell);
        state.districtHeaders.set(districtKey, heading);
      }
      const heading = state.districtHeaders.get(districtKey);
      const count = countByDistrict.get(districtKey) ?? 0;
      const countTemplate = count === 1 ? headerLabels.headerCountOne : headerLabels.headerCountMany;
      const downloaded = getDownloadedLabel(state, districtKey);
      const marker = downloaded ? ` · ${downloaded}` : "";
      heading.firstElementChild.textContent = `${label} · ${replaceTemplate(countTemplate ?? "", {
        COUNT: String(count),
      })}${marker}`;
      return heading;
    };

    state.districtHeaders.forEach((heading) => heading.remove());
    orderedRows
      .filter((row) => viewSet.has(row))
      .forEach((row, index, visibleRows) => {
        if (grouped) {
          const previous = visibleRows[index - 1];
          if (!previous || previous.dataset.districtKey !== row.dataset.districtKey) {
            tableBody.insertBefore(
              headingFor(row.dataset.districtKey, row.dataset.districtLabel || state.unknownLabel),
              state.emptyRow,
            );
          }
        }
        row.classList.remove("hidden");
        tableBody.insertBefore(row, state.emptyRow);
      });
    orderedRows
      .filter((row) => !viewSet.has(row))
      .forEach((row) => {
        row.classList.add("hidden");
        tableBody.insertBefore(row, state.emptyRow);
      });
    state.emptyRow?.classList.toggle("hidden", viewRows.length > 0);
  }

  function getDownloadedLabel(state, districtKey) {
    const savedAt = state.downloadedDistricts[districtKey];
    if (!savedAt) return "";
    const date = new Date(savedAt);
    if (Number.isNaN(date.getTime())) return "";
    const time = date.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
    return replaceTemplate(state.downloadedTimeTemplate, { TIME: time });
  }

  function updateDistrictCounts(state, sheetSelection) {
    const counts = new Map();
    state.rows
      .filter((row) => !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet))
      .forEach((row) => {
        counts.set(row.dataset.districtKey, (counts.get(row.dataset.districtKey) ?? 0) + 1);
      });
    const districtSearch =
      state.filterPanel.querySelector("[data-district-search]")?.value.trim().toLocaleLowerCase() ?? "";
    state.filterOptions.districtTarget.querySelectorAll("[data-filter-option-row]").forEach((item) => {
      const count = item.querySelector("[data-option-count]");
      if (count) count.textContent = String(counts.get(item.dataset.filterOptionKey) ?? 0);
      const text = item.querySelector("[data-option-text]")?.textContent.toLocaleLowerCase() ?? "";
      item.classList.toggle("hidden", !text.includes(districtSearch));
      const marker = item.querySelector("[data-downloaded-marker]");
      const downloaded = getDownloadedLabel(state, item.dataset.filterOptionKey);
      if (marker) {
        marker.textContent = downloaded;
        marker.classList.toggle("hidden", !downloaded);
      }
    });
  }

  function updateStatusTabs(state) {
    state.toolbar.querySelectorAll("[data-status-filter]").forEach((button) => {
      const selected = state.statusFilter
        ? button.dataset.statusFilter === state.statusFilter
        : button.dataset.statusFilter === "all";
      button.setAttribute("aria-pressed", String(selected));
      button.classList.toggle("btn-primary", selected);
      button.classList.toggle("btn-secondary", !selected);
    });
  }

  function applyFilters(state) {
    const { rows: baseRows, districtSelection, sheetSelection } = getBaseRows(state);
    const viewRows = getViewRows(state, baseRows);
    renderRows(state, viewRows);
    updateDistrictCounts(state, sheetSelection);
    updateSummary(state, baseRows, viewRows, districtSelection, sheetSelection);
    updateStatusTabs(state);

    const missingChoice = baseRows.some(
      (row) =>
        row.dataset.status === "choose" && !row.querySelector("select[name^='choice_']")?.value,
    );
    if (state.downloadError) {
      state.downloadError.classList.toggle(
        "hidden",
        !state.downloadAttempted || !missingChoice,
      );
    }
  }

  function bindFilterControls(state, apply) {
    const filterPanel = state.filterPanel;
    filterPanel.querySelectorAll("[data-filter-option]").forEach((checkbox) => {
      checkbox.addEventListener("change", apply);
    });
    filterPanel.querySelectorAll("[data-filter-all]").forEach((checkbox) => {
      checkbox.addEventListener("change", () => {
        filterPanel
          .querySelectorAll(`[data-filter-option="${checkbox.dataset.filterAll}"]`)
          .forEach((option) => {
            option.checked = checkbox.checked;
          });
        apply();
      });
    });
    filterPanel.querySelector("[data-district-search]")?.addEventListener("input", apply);
    filterPanel.querySelector("[data-po-search]")?.addEventListener("input", apply);
    state.toolbar.querySelectorAll("[data-status-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        const next = button.dataset.statusFilter;
        state.statusFilter = next === "all" || state.statusFilter === next ? null : next;
        apply();
      });
    });
    filterPanel.querySelector("[data-clear-filters]")?.addEventListener("click", () => {
      filterPanel.querySelectorAll("[data-filter-option]").forEach((option) => {
        option.checked = true;
      });
      filterPanel.querySelector("[data-district-search]").value = "";
      filterPanel.querySelector("[data-po-search]").value = "";
      state.statusFilter = null;
      apply();
    });
  }

  function bindExportControls(state, apply) {
    const form = state.downloadForm;
    form.querySelectorAll("[data-order-mode]").forEach((button) => {
      button.addEventListener("click", () => {
        const mode = button.dataset.orderMode;
        form.querySelector("[data-order-mode-value]").value = mode;
        form.querySelectorAll("[data-order-mode]").forEach((item) => {
          const selected = item === button;
          item.setAttribute("aria-pressed", String(selected));
          item.classList.toggle("btn-primary", selected);
          item.classList.toggle("btn-secondary", !selected);
        });
        const separator = form.querySelector("[data-district-separators]");
        const control = form.querySelector("[data-separator-control]");
        if (separator) {
          separator.disabled = mode !== "district";
          if (mode !== "district") separator.checked = false;
        }
        control?.classList.toggle("opacity-50", mode !== "district");
        apply();
      });
    });
    form.querySelectorAll("[data-export-toggle], [data-district-separators]").forEach((input) => {
      input.addEventListener("change", apply);
    });
    form.querySelectorAll("select[name^='choice_']").forEach((select) => {
      select.addEventListener("change", () => {
        if (select.value) fillMatchingChoices(form, select);
        apply();
      });
    });
  }

  function fillMatchingChoices(form, selected) {
    const signature = Array.from(selected.options)
      .slice(1)
      .map((option) => option.value)
      .join("\u0000");
    form.querySelectorAll("select[name^='choice_']").forEach((other) => {
      if (other === selected || other.value) return;
      const otherSignature = Array.from(other.options)
        .slice(1)
        .map((option) => option.value)
        .join("\u0000");
      if (signature === otherSignature) {
        other.value = selected.value;
        other.dispatchEvent(new Event("change", { bubbles: true }));
      }
    });
  }

  function markDownloadedDistricts(state, includedRows, apply) {
    const included = new Set(
      includedRows
        .filter((row) => row.dataset.status === "found" || row.dataset.status === "choose")
        .map((row) => row.dataset.delivery),
    );
    const printableByDistrict = new Map();
    state.rows.forEach((row) => {
      if (row.dataset.status !== "found" && row.dataset.status !== "choose") return;
      const deliveries = printableByDistrict.get(row.dataset.districtKey) ?? [];
      deliveries.push(row.dataset.delivery);
      printableByDistrict.set(row.dataset.districtKey, deliveries);
    });
    const next = { ...state.downloadedDistricts };
    let marked = false;
    printableByDistrict.forEach((deliveries, districtKey) => {
      if (deliveries.length && deliveries.every((delivery) => included.has(delivery))) {
        next[districtKey] = new Date().toISOString();
        marked = true;
      }
    });
    if (!marked) return;
    try {
      sessionStorage.setItem(state.storageKey, JSON.stringify(next));
      state.downloadedDistricts = next;
      apply();
    } catch {
      state.uiError.textContent =
        state.toolbar.querySelector("[data-storage-error-label]")?.textContent.trim() ?? "";
      state.uiError.classList.remove("hidden");
    }
  }

  function bindDownload(state, apply) {
    const form = state.downloadForm;
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      state.downloadAttempted = true;
      const { rows: baseRows } = getBaseRows(state);
      const missingChoice = baseRows.some(
        (row) =>
          row.dataset.status === "choose" && !row.querySelector("select[name^='choice_']")?.value,
      );
      if (missingChoice) {
        const search = state.filterPanel.querySelector("[data-po-search]");
        if (state.statusFilter || search?.value.trim()) {
          state.statusFilter = null;
          search.value = "";
          apply();
        }
        if (state.downloadError) {
          state.downloadError.textContent = state.downloadError.dataset.defaultMessage;
          state.downloadError.classList.remove("hidden");
        }
        return;
      }

      state.downloadError?.classList.add("hidden");
      state.downloadButton.disabled = true;
      state.downloadButton.setAttribute("aria-busy", "true");
      state.uiError.classList.add("hidden");
      const formData = new FormData(form);
      const failureLabel =
        state.toolbar.querySelector("[data-download-error-label]")?.dataset.downloadErrorLabel ?? "";
      let failureMessage = failureLabel;

      fetch(form.action, {
        method: "POST",
        body: formData,
        credentials: "same-origin",
        headers: { Accept: "application/pdf" },
      })
        .then(async (response) => {
          if (!response.ok) {
            const contentType = (response.headers.get("Content-Type") ?? "")
              .split(";", 1)[0]
              .trim()
              .toLowerCase();
            if (contentType === "text/plain") {
              failureMessage = (await response.text()).trim() || failureMessage;
            }
            throw new Error(failureMessage);
          }
          const blob = await response.blob();
          if (!blob.type.includes("application/pdf")) throw new Error(failureLabel);
          const disposition = response.headers.get("Content-Disposition") ?? "";
          const filename = disposition.match(/filename="([^"]+)"/i)?.[1];
          if (!filename) throw new Error(failureLabel);

          const objectUrl = URL.createObjectURL(blob);
          const link = document.createElement("a");
          link.href = objectUrl;
          link.download = filename;
          document.body.append(link);
          link.click();
          link.remove();
          window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
          markDownloadedDistricts(state, baseRows, apply);
        })
        .catch(() => {
          state.uiError.textContent = failureMessage;
          state.uiError.classList.remove("hidden");
        })
        .finally(() => {
          state.downloadButton.disabled = false;
          state.downloadButton.removeAttribute("aria-busy");
        });
    });
  }

  function initializePoPrintResults() {
    const form = document.querySelector("[data-po-download]");
    const filterPanel = form?.querySelector("[data-po-filters]");
    if (!form || !filterPanel || form.dataset.filtersInitialized === "true") return;
    form.dataset.filtersInitialized = "true";

    const rows = Array.from(form.querySelectorAll("[data-po-row]"));
    const unknownLabel =
      filterPanel.querySelector("[data-unknown-district-label]")?.textContent.trim() ?? "";
    const toolbar = form.querySelector("[data-po-toolbar]");
    const labels = toolbar.querySelector("[data-copy-label]")?.dataset ?? {};
    prepareCopyButtons(rows, labels);
    const filterOptions = initializeFilterOptions(filterPanel, rows, unknownLabel);
    const state = createFilterState(form, filterPanel, filterOptions);
    const apply = () => applyFilters(state);

    bindFilterControls(state, apply);
    bindExportControls(state, apply);
    bindDownload(state, apply);
    apply();
  }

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
    if (event.detail?.target?.id === "print-documents-results") initializePoPrintResults();
  });
  initializePoPrintResults();
})();
