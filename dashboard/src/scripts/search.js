function normalizeQuery(str) {
  return String(str ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .trim();
}

function getNormalizedBase() {
  const raw = document.body?.dataset?.base || '/';
  return raw.endsWith('/') ? raw : `${raw}/`;
}

function resolveRouteHref(href) {
  const base = getNormalizedBase();
  const clean = String(href || '/').replace(/^\/+/, '');
  return `${base}${clean}`;
}

function isEditableTarget(el) {
  if (!el) return false;
  const tag = el.tagName?.toLowerCase();
  if (tag === 'input' || tag === 'textarea' || tag === 'select') return true;
  if (el.isContentEditable) return true;
  return false;
}

export function initSearchDialog() {
  const dialog = document.getElementById('editorial-search-dialog');
  if (!dialog || dialog.dataset.searchBound === 'true') return;
  dialog.dataset.searchBound = 'true';

  const input = document.getElementById('editorial-search-input');
  const resultsEl = document.getElementById('editorial-search-results');
  const statusEl = document.getElementById('editorial-search-status');
  const openButtons = document.querySelectorAll('[data-search-open]');
  const closeButtons = dialog.querySelectorAll('[data-search-close]');

  let indexData = null;
  let loadingPromise = null;
  let visibleItems = [];
  let activeIndex = -1;

  async function loadIndex() {
    if (indexData) return indexData;
    if (!loadingPromise) {
      const base = getNormalizedBase();
      const url = new URL('data/search-index.json', new URL(base, window.location.origin));
      loadingPromise = fetch(url.toString())
        .then((res) => {
          if (!res.ok) throw new Error(`HTTP ${res.status}`);
          return res.json();
        })
        .then((rows) => {
          indexData = Array.isArray(rows) ? rows : [];
          return indexData;
        })
        .catch(() => {
          indexData = [];
          return indexData;
        });
    }
    return loadingPromise;
  }

  function scoreEntry(entry, tokens, fullQuery) {
    const labelNorm = normalizeQuery(entry.label);
    const detailNorm = normalizeQuery(entry.detail);
    const kindNorm = normalizeQuery(entry.kind);
    const hay = `${labelNorm} ${detailNorm} ${kindNorm} ${entry.keywords || ''}`;

    for (const tok of tokens) {
      if (!hay.includes(tok)) return -1;
    }

    let score = 0;
    if (labelNorm === fullQuery) score += 100;
    else if (labelNorm.startsWith(fullQuery)) score += 60;
    else if (labelNorm.includes(fullQuery)) score += 35;
    if (kindNorm.startsWith(fullQuery)) score += 20;
    if (detailNorm.includes(fullQuery)) score += 10;
    return score;
  }

  function filterEntries(query) {
    if (!indexData) return [];
    const norm = normalizeQuery(query);
    if (!norm) {
      const defaults = [];
      for (const kind of ['Departamento', 'Delito', 'Conjunto', 'Informe']) {
        const subset = indexData.filter((e) => e.kind === kind).slice(0, 3);
        defaults.push(...subset);
      }
      return defaults;
    }
    const tokens = norm.split(/\s+/).filter(Boolean);
    const scored = [];
    for (const entry of indexData) {
      const s = scoreEntry(entry, tokens, norm);
      if (s >= 0) scored.push({ entry, s });
    }
    scored.sort((a, b) => b.s - a.s || a.entry.label.localeCompare(b.entry.label, 'es'));
    return scored.slice(0, 30).map((item) => item.entry);
  }

  function setActiveIndex(nextIdx) {
    const links = resultsEl.querySelectorAll('.search-result-link');
    if (links.length === 0) {
      activeIndex = -1;
      return;
    }
    activeIndex = Math.max(0, Math.min(links.length - 1, nextIdx));
    links.forEach((el, i) => {
      const isCurrent = i === activeIndex;
      el.classList.toggle('is-active', isCurrent);
      el.parentElement?.setAttribute('aria-selected', isCurrent ? 'true' : 'false');
      if (isCurrent) {
        el.scrollIntoView({ block: 'nearest' });
      }
    });
  }

  function renderResults(query) {
    visibleItems = filterEntries(query);
    resultsEl.innerHTML = '';
    activeIndex = -1;

    if (!indexData) {
      statusEl.textContent = 'Cargando índice...';
      return;
    }

    if (visibleItems.length === 0) {
      const li = document.createElement('li');
      li.className = 'search-empty';
      li.setAttribute('role', 'presentation');
      li.textContent = 'Sin coincidencias para esa búsqueda.';
      resultsEl.appendChild(li);
      statusEl.textContent = '0 resultados';
      return;
    }

    const fragment = document.createDocumentFragment();
    visibleItems.forEach((entry, i) => {
      const li = document.createElement('li');
      li.className = 'search-result-item';
      li.setAttribute('role', 'option');
      li.setAttribute('aria-selected', 'false');

      const a = document.createElement('a');
      a.className = 'search-result-link';
      a.href = resolveRouteHref(entry.href);
      a.dataset.resultIndex = String(i);
      a.addEventListener('click', () => {
        dialog.close();
      });

      const copy = document.createElement('span');
      copy.className = 'search-result-copy';

      const labelEl = document.createElement('span');
      labelEl.className = 'search-result-label';
      labelEl.textContent = entry.label;

      const detailEl = document.createElement('span');
      detailEl.className = 'search-result-detail';
      detailEl.textContent = entry.detail;

      copy.append(labelEl, detailEl);

      const badge = document.createElement('span');
      badge.className = 'search-result-kind';
      badge.textContent = entry.kind;

      a.append(copy, badge);
      li.appendChild(a);
      fragment.appendChild(li);
    });

    resultsEl.appendChild(fragment);
    setActiveIndex(0);

    const hasQuery = normalizeQuery(query).length > 0;
    statusEl.textContent = hasQuery
      ? `${visibleItems.length} ${visibleItems.length === 1 ? 'resultado' : 'resultados'}`
      : `${indexData.length} elementos disponibles`;
  }

  async function openDialog() {
    if (!dialog.open) {
      dialog.showModal();
    }
    if (input) {
      input.focus();
      input.select();
    }
    await loadIndex();
    renderResults(input ? input.value : '');
  }

  function closeDialog() {
    if (dialog.open) {
      dialog.close();
    }
  }

  openButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      openDialog();
    });
  });

  closeButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      closeDialog();
    });
  });

  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) {
      closeDialog();
    }
  });

  if (input) {
    input.addEventListener('input', () => {
      renderResults(input.value);
    });

    input.addEventListener('keydown', (event) => {
      if (event.key === 'ArrowDown') {
        event.preventDefault();
        setActiveIndex(activeIndex + 1);
      } else if (event.key === 'ArrowUp') {
        event.preventDefault();
        setActiveIndex(activeIndex - 1);
      } else if (event.key === 'Enter' && activeIndex >= 0 && visibleItems[activeIndex]) {
        event.preventDefault();
        const targetHref = resolveRouteHref(visibleItems[activeIndex].href);
        closeDialog();
        window.location.assign(targetHref);
      } else if (event.key === 'Escape') {
        event.preventDefault();
        closeDialog();
      }
    });
  }

  document.addEventListener('keydown', (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      if (dialog.open) closeDialog();
      else openDialog();
      return;
    }

    if (
      event.key === '/' &&
      !event.metaKey &&
      !event.ctrlKey &&
      !event.altKey &&
      !dialog.open &&
      !isEditableTarget(document.activeElement)
    ) {
      event.preventDefault();
      openDialog();
    }
  });
}
