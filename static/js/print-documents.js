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
    const districtHeadings = new Map();
    const unknownLabel =
      filterPanel.querySelector("[data-unknown-district-label]")?.textContent.trim() ?? "";
    const uiError = downloadForm.querySelector("[data-po-ui-error]");
    const downloadError = downloadForm.querySelector("[data-download-error]");
    const viewingSummary = downloadForm.querySelector("[data-viewing-summary]");
    const viewingTemplate = viewingSummary?.textContent.trim() ?? "";
    const downloadButton = downloadForm.querySelector("[data-download-button]");
    const downloadFailureMessage =
      downloadForm.querySelector("[data-download-error-label]")?.dataset.downloadErrorLabel ?? "";
    const labels = downloadForm.querySelector("[data-copy-label]")?.dataset ?? {};
    const districtHeaderLabels =
      downloadForm.querySelector("[data-district-header-template]")?.dataset ?? {};
    const downloadedTimeTemplate =
      downloadForm.querySelector("[data-downloaded-time-template]")?.dataset
        .downloadedTimeTemplate ?? "";
    const folderPath = downloadForm.querySelector('[name="folder_path"]')?.value ?? "";
    const storageKey = `po-downloaded-districts:${folderPath}`;
    let downloadedDistricts = {};

    const showUiError = (message) => {
      if (!uiError) return;
      uiError.textContent = message;
      uiError.classList.remove("hidden");
    };
    const clearUiError = () => {
      if (!uiError) return;
      uiError.textContent = "";
      uiError.classList.add("hidden");
    };
    const replaceTemplate = (template, replacements) =>
      Object.entries(replacements).reduce(
        (value, [key, replacement]) => value.replaceAll(`__${key}__`, replacement),
        template,
      );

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
      showUiError(downloadForm.querySelector("[data-storage-error-label]")?.textContent.trim() ?? "");
    }

    const downloadedLabel = (districtKey) => {
      const savedAt = downloadedDistricts[districtKey];
      if (!savedAt) return "";
      const date = new Date(savedAt);
      if (Number.isNaN(date.getTime())) return "";
      const time = date.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" });
      return replaceTemplate(downloadedTimeTemplate, { TIME: time });
    };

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

      const poCell = row.querySelector("[data-po-raw]");
      const poOriginal = poCell?.querySelector("[data-po-original]");
      const copyButton = poCell?.querySelector("[data-copy-po]");
      if (poCell && poOriginal && copyButton) {
        const groups = poCell.dataset.poRaw.match(/\d+/g);
        const lastNumberGroup = groups?.[groups.length - 1];
        if (lastNumberGroup) {
          copyButton.classList.remove("hidden");
          poOriginal.hidden = true;
          copyButton.dataset.copyValue = lastNumberGroup;
          copyButton.setAttribute("aria-label", `${labels.copyLabel ?? ""}: ${lastNumberGroup}`);
        } else {
          copyButton.classList.add("hidden");
          poOriginal.hidden = false;
        }
      }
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
      label.append(checkbox, text);
      if (type === "district") {
        const downloaded = document.createElement("span");
        downloaded.className = "hidden text-xs text-emerald-700";
        downloaded.dataset.downloadedMarker = "";
        label.append(downloaded);
      }
      label.append(count);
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
    let statusFilter = null;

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

    const updateSummary = (baseRows, viewRows, districtSelection, sheetSelection) => {
      const red = baseRows.filter((row) => row.dataset.needsPo === "true").length;
      const found = baseRows.filter((row) => row.dataset.status === "found").length;
      const chooseRows = baseRows.filter((row) => row.dataset.status === "choose");
      const manual = baseRows.filter((row) => row.dataset.status === "manual").length;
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

      baseRows.forEach((row) => {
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
        includePlaceholder && baseRows.some(
          (row) => row.dataset.status === "manual" && row.dataset.needsPo === "true",
        );
      if (downloadButton) downloadButton.disabled = found + chooseRows.length === 0 && !placeholderAllowed;

      const districtFilter = downloadForm.querySelector("[data-district-filter-active]");
      if (districtFilter) districtFilter.value = districtSelection.filtered ? "on" : "";
      const idContainer = downloadForm.querySelector("[data-delivery-filter-fields]");
      if (idContainer) {
        idContainer.replaceChildren();
        baseRows.forEach((row) => {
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

      const searchQuery = filterPanel.querySelector("[data-po-search]")?.value.trim();
      const isViewingFiltered = Boolean(statusFilter || searchQuery);
      if (viewingSummary) {
        viewingSummary.classList.toggle("hidden", !isViewingFiltered);
        if (isViewingFiltered) {
          viewingSummary.textContent = replaceTemplate(viewingTemplate, {
            VISIBLE: String(viewRows.length),
            TOTAL: String(baseRows.length),
            PDF: String(found + chooseRows.length),
          });
        }
      }
    };

    const applyFilters = () => {
      const districtSelection = getSelection("district");
      const sheetSelection = getSelection("sheet");
      const baseRows = rows.filter((row) => {
        const districtMatch =
          !districtSelection.filtered || districtSelection.selected.has(row.dataset.districtKey);
        const sheetMatch =
          !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet);
        return districtMatch && sheetMatch;
      });

      const groupByDistrict =
        downloadForm.querySelector("[data-order-mode-value]")?.value === "district";
      const search = filterPanel.querySelector("[data-po-search]");
      const query = search?.value.trim().toLocaleLowerCase() ?? "";
      const isNumericQuery = /^\d+$/.test(query);
      const viewRows = baseRows.filter((row) => {
        const matchesStatus = !statusFilter || row.dataset.status === statusFilter;
        const delivery = row.dataset.delivery.toLocaleLowerCase();
        const poRaw = row.querySelector("[data-po-raw]")?.dataset.poRaw ?? "";
        const numberGroups = poRaw.match(/\d+/g) ?? [];
        const poSuffix = numberGroups[numberGroups.length - 1] ?? "";
        const matchesQuery =
          !query ||
          delivery.includes(query) ||
          (isNumericQuery && poSuffix.includes(query));
        return matchesStatus && matchesQuery;
      });
      const viewSet = new Set(viewRows);
      rows.forEach((row) => row.classList.toggle("hidden", !viewSet.has(row)));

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
      const visibleByDistrict = new Map();
      viewRows.forEach((row) => {
        visibleByDistrict.set(
          row.dataset.districtKey,
          (visibleByDistrict.get(row.dataset.districtKey) ?? 0) + 1,
        );
      });
      downloadForm.querySelectorAll("[data-district-col]").forEach((column) => {
        column.classList.toggle("hidden", groupByDistrict);
      });
      const headingFor = (districtKey, label) => {
        if (!districtHeadings.has(districtKey)) {
          const heading = document.createElement("tr");
          heading.className = "bg-slate-50 text-xs font-semibold text-slate-700";
          heading.dataset.districtHeading = districtKey;
          const cell = document.createElement("th");
          cell.colSpan =
            Number(emptyRow?.firstElementChild?.colSpan ?? 7) - Number(groupByDistrict);
          cell.scope = "rowgroup";
          cell.className = "px-3 py-2 text-left";
          heading.append(cell);
          districtHeadings.set(districtKey, heading);
        }
        const heading = districtHeadings.get(districtKey);
        const count = visibleByDistrict.get(districtKey) ?? 0;
        const countTemplate =
          count === 1
            ? districtHeaderLabels.headerCountOne
            : districtHeaderLabels.headerCountMany;
        const countLabel = replaceTemplate(countTemplate ?? "", { COUNT: String(count) });
        const downloaded = downloadedLabel(districtKey);
        const marker = downloaded ? ` · ${downloaded}` : "";
        heading.firstElementChild.textContent = `${label} · ${countLabel}${marker}`;
        return heading;
      };
      districtHeadings.forEach((heading) => heading.remove());
      orderedRows
        .filter((row) => viewSet.has(row))
        .forEach((row, index, orderedViewRows) => {
          if (groupByDistrict) {
            const previous = orderedViewRows[index - 1];
            if (!previous || previous.dataset.districtKey !== row.dataset.districtKey) {
              tbody.insertBefore(
                headingFor(row.dataset.districtKey, row.dataset.districtLabel || unknownLabel),
                emptyRow,
              );
            }
          }
          tbody.insertBefore(row, emptyRow);
        });
      orderedRows
        .filter((row) => !viewSet.has(row))
        .forEach((row) => tbody.insertBefore(row, emptyRow));
      if (emptyRow) emptyRow.classList.toggle("hidden", viewRows.length > 0);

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
      const districtSearch = filterPanel.querySelector("[data-district-search]");
      districtTarget.querySelectorAll("[data-filter-option-row]").forEach((item) => {
        const count = item.querySelector("[data-option-count]");
        if (count) count.textContent = String(sheetCounts.get(item.dataset.filterOptionKey) ?? 0);
        const optionText = item.querySelector("[data-option-text]");
        const text = optionText?.textContent.toLocaleLowerCase() ?? "";
        item.classList.toggle("hidden", !text.includes(districtSearch?.value.trim().toLocaleLowerCase() ?? ""));
        const marker = item.querySelector("[data-downloaded-marker]");
        const downloaded = downloadedLabel(item.dataset.filterOptionKey);
        if (marker) {
          marker.textContent = downloaded;
          marker.classList.toggle("hidden", !downloaded);
        }
      });
      document.querySelectorAll("[data-status-filter]").forEach((button) => {
        const selected = statusFilter
          ? button.dataset.statusFilter === statusFilter
          : button.dataset.statusFilter === "all";
        button.setAttribute("aria-pressed", String(selected));
        button.classList.toggle("border-slate-500", selected);
        button.classList.toggle("font-semibold", selected);
      });
      updateSummary(baseRows, viewRows, districtSelection, sheetSelection);
      const missingChoice = baseRows.some(
        (row) =>
          row.dataset.status === "choose" &&
          !row.querySelector("select[name^='choice_']")?.value,
      );
      if (downloadError) downloadError.classList.toggle("hidden", !downloadAttempted || !missingChoice);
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
    filterPanel.querySelector("[data-po-search]")?.addEventListener("input", applyFilters);
    document.querySelectorAll("[data-status-filter]").forEach((button) => {
      button.addEventListener("click", () => {
        const nextFilter = button.dataset.statusFilter;
        statusFilter = nextFilter === "all" || statusFilter === nextFilter ? null : nextFilter;
        applyFilters();
      });
    });
    filterPanel.querySelector("[data-clear-filters]")?.addEventListener("click", () => {
      filterPanel.querySelectorAll("[data-filter-option]").forEach((option) => {
        option.checked = true;
      });
      const districtSearch = filterPanel.querySelector("[data-district-search]");
      const poSearch = filterPanel.querySelector("[data-po-search]");
      if (districtSearch) districtSearch.value = "";
      if (poSearch) poSearch.value = "";
      statusFilter = null;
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
      select.addEventListener("change", () => {
        if (select.value) {
          const signature = Array.from(select.options)
            .slice(1)
            .map((option) => option.value)
            .join("\u0000");
          downloadForm.querySelectorAll("select[name^='choice_']").forEach((other) => {
            if (other === select || other.value) return;
            const otherSignature = Array.from(other.options)
              .slice(1)
              .map((option) => option.value)
              .join("\u0000");
            if (signature === otherSignature) {
              other.value = select.value;
              other.dispatchEvent(new Event("change", { bubbles: true }));
            }
          });
        }
        applyFilters();
      });
    });
    rows.forEach((row) => {
      const copyButton = row.querySelector("[data-copy-po]");
      const feedback = row.querySelector("[data-copy-feedback]");
      if (!copyButton || !feedback) return;
      let feedbackTimer = 0;
      copyButton.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(copyButton.dataset.copyValue);
          feedback.textContent = labels.copiedLabel ?? "";
          feedback.classList.remove("hidden");
        } catch {
          feedback.textContent = labels.copyErrorLabel ?? "";
          feedback.classList.remove("hidden");
        }
        window.clearTimeout(feedbackTimer);
        feedbackTimer = window.setTimeout(() => {
          feedback.textContent = "";
          feedback.classList.add("hidden");
        }, 2000);
      });
    });

    const markDownloadedDistricts = (includedRows) => {
      const included = new Set(
        includedRows
          .filter((row) => row.dataset.status === "found" || row.dataset.status === "choose")
          .map((row) => row.dataset.delivery),
      );
      const printableByDistrict = new Map();
      rows.forEach((row) => {
        if (row.dataset.status !== "found" && row.dataset.status !== "choose") return;
        const deliveries = printableByDistrict.get(row.dataset.districtKey) ?? [];
        deliveries.push(row.dataset.delivery);
        printableByDistrict.set(row.dataset.districtKey, deliveries);
      });
      const next = { ...downloadedDistricts };
      let marked = false;
      printableByDistrict.forEach((deliveries, districtKey) => {
        if (deliveries.length && deliveries.every((delivery) => included.has(delivery))) {
          next[districtKey] = new Date().toISOString();
          marked = true;
        }
      });
      if (!marked) return;
      try {
        sessionStorage.setItem(storageKey, JSON.stringify(next));
        downloadedDistricts = next;
        applyFilters();
      } catch {
        showUiError(downloadForm.querySelector("[data-storage-error-label]")?.textContent.trim() ?? "");
      }
    };

    downloadForm.addEventListener("submit", (event) => {
      event.preventDefault();
      downloadAttempted = true;
      const districtSelection = getSelection("district");
      const sheetSelection = getSelection("sheet");
      const baseRows = rows.filter((row) => {
        const districtMatch =
          !districtSelection.filtered || districtSelection.selected.has(row.dataset.districtKey);
        const sheetMatch =
          !sheetSelection.filtered || sheetSelection.selected.has(row.dataset.sheet);
        return districtMatch && sheetMatch;
      });
      const missingChoice = baseRows.some(
        (row) =>
          row.dataset.status === "choose" &&
          !row.querySelector("select[name^='choice_']")?.value,
      );
      if (missingChoice) {
        const poSearch = filterPanel.querySelector("[data-po-search]");
        if (statusFilter || poSearch?.value.trim()) {
          statusFilter = null;
          if (poSearch) poSearch.value = "";
          applyFilters();
        }
        if (downloadError) {
          downloadError.textContent = downloadError.dataset.defaultMessage;
          downloadError.classList.remove("hidden");
        }
        return;
      }
      if (downloadError) downloadError.classList.add("hidden");
      if (downloadButton) {
        downloadButton.disabled = true;
        downloadButton.setAttribute("aria-busy", "true");
      }
      clearUiError();
      const formData = new FormData(downloadForm);
      let failureMessage = downloadFailureMessage;
      fetch(downloadForm.action, {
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
          if (!blob.type.includes("application/pdf")) {
            throw new Error(downloadFailureMessage);
          }
          const disposition = response.headers.get("Content-Disposition") ?? "";
          const filename = disposition.match(/filename="([^"]+)"/i)?.[1];
          if (!filename) {
            throw new Error(downloadFailureMessage);
          }
          const objectUrl = URL.createObjectURL(blob);
          const link = document.createElement("a");
          link.href = objectUrl;
          link.download = filename;
          document.body.append(link);
          link.click();
          link.remove();
          window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000);
          markDownloadedDistricts(baseRows);
        })
        .catch(() => showUiError(failureMessage))
        .finally(() => {
          if (downloadButton) {
            downloadButton.disabled = false;
            downloadButton.removeAttribute("aria-busy");
          }
        });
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
