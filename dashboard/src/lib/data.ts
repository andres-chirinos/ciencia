/**
 * Offline-first local data loader, modal dialog light-dismiss fallback,
 * and Modern Web Guidance accessible sortable table enhancer.
 */

export interface SummaryPayload {
  kpis: {
    total_works: number;
    total_oa_works: number;
    oa_rate: number;
    total_citations: number;
    avg_citations: number;
    active_institutions: number;
    partner_countries: number;
    intl_collab_rate: number;
    departments_covered: number;
    departments_total?: number;
    corpus_works_count: number;
    year_range: [number, number];
  };
  annual_trends: Array<Record<string, any>>;
  institutions: Array<Record<string, any>>;
  collaborations: Array<Record<string, any>>;
  topics: Array<Record<string, any>>;
  departments: Array<{
    codigo_ine: string;
    department: string;
    sigla: string;
    institutions_count: number;
    works_count: number;
    oa_works_count: number;
    cited_by_count: number;
  }>;
  oa_status_breakdown?: Array<{ code: string; label_es: string; works_count: number }>;
  recent_works: Array<Record<string, any>>;
  top_cited_works: Array<Record<string, any>>;
  provenance?: { generated_at?: string; sources?: string[] };
}

export interface WorksPayload {
  count: number;
  works: Array<Record<string, any>>;
}

export interface DatasetColumnSpec {
  key: string;
  label: string;
  type: string;
}

export interface DatasetEntry {
  slug: string;
  title: string;
  subtitle: string;
  description: string;
  period: string;
  rows_count: number;
  columns_count: number;
  download_csv: string;
  size_bytes: number;
  visible_columns: DatasetColumnSpec[];
  rows: Array<Record<string, string>>;
}

export interface DatasetsCatalogPayload {
  generated_at: string;
  datasets: DatasetEntry[];
}

export function getAppBase(): string {
  const meta = document.querySelector('meta[name="app-base"]');
  const raw = meta?.getAttribute('content') || '/';
  return raw.endsWith('/') ? raw : `${raw}/`;
}

export function assetUrl(relativePath: string): string {
  const base = getAppBase();
  return `${base}${relativePath.replace(/^\//, '')}`;
}

let _summaryPromise: Promise<SummaryPayload> | null = null;
let _worksPromise: Promise<WorksPayload> | null = null;
let _datasetsPromise: Promise<DatasetsCatalogPayload> | null = null;

export function loadSummary(): Promise<SummaryPayload> {
  if (!_summaryPromise) {
    _summaryPromise = fetch(assetUrl('data/dashboard_summary.json')).then((res) => {
      if (!res.ok) throw new Error(`No se pudo cargar el resumen (${res.status})`);
      return res.json();
    });
  }
  return _summaryPromise;
}

export function loadWorks(): Promise<WorksPayload> {
  if (!_worksPromise) {
    _worksPromise = fetch(assetUrl('data/bolivia_works.json')).then((res) => {
      if (!res.ok) throw new Error(`No se pudo cargar el corpus (${res.status})`);
      return res.json();
    });
  }
  return _worksPromise;
}

export function loadDatasetsCatalog(): Promise<DatasetsCatalogPayload> {
  if (!_datasetsPromise) {
    _datasetsPromise = fetch(assetUrl('data/datasets_catalog.json')).then((res) => {
      if (!res.ok) throw new Error(`No se pudo cargar el catálogo de datos (${res.status})`);
      return res.json();
    });
  }
  return _datasetsPromise;
}

/**
 * Fallback light-dismiss for browsers lacking `<dialog closedby="any">`.
 * Checks pointer coordinates on both pointerdown and pointerup.
 */
export function attachDialogLightDismiss(dialog: HTMLDialogElement): void {
  if ('closedBy' in HTMLDialogElement.prototype) return;
  const outside = (e: PointerEvent) => {
    const r = dialog.getBoundingClientRect();
    return (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    );
  };
  let pressedOutside = false;
  dialog.addEventListener('pointerdown', (e) => {
    pressedOutside = outside(e);
  });
  dialog.addEventListener('pointerup', (e) => {
    if (pressedOutside && outside(e) && dialog.open) {
      dialog.close();
    }
  });
}

const ES_COLLATOR = new Intl.Collator('es', { numeric: true, sensitivity: 'base' });

/**
 * Enhance a semantic `<table>` with accessible column sorting following
 * Modern Web Guidance: invoker command `--sort` + click fallback,
 * `aria-sort` on active `<th>` only, DOM node reordering via `moveBefore`/append,
 * and polite `role="status"` announcements.
 */
export function enhanceSortableTable(
  table: HTMLTableElement,
  statusEl?: HTMLElement | null
): void {
  if (table.dataset.sortBound === 'true') return;
  table.dataset.sortBound = 'true';

  const sortBy = (button: HTMLButtonElement) => {
    const th = button.closest('th');
    const tbody = table.tBodies[0];
    if (!th || !tbody || !table.tHead) return;

    const current = th.getAttribute('aria-sort');
    const direction = current === 'ascending' ? 'descending' : 'ascending';

    for (const cell of Array.from(table.tHead.rows[0].cells)) {
      cell.removeAttribute('aria-sort');
    }
    th.setAttribute('aria-sort', direction);

    const colIndex = th.cellIndex;
    const colType = th.dataset.type || 'text';
    const factor = direction === 'ascending' ? 1 : -1;

    const rows = Array.from(tbody.rows);
    const keyed = rows.map((row) => {
      const cell = row.cells[colIndex];
      const raw = cell?.dataset.value ?? cell?.textContent?.trim() ?? '';
      return { row, raw, num: Number(raw) };
    });

    keyed.sort((a, b) => {
      if (colType === 'number') {
        const av = Number.isFinite(a.num) ? a.num : 0;
        const bv = Number.isFinite(b.num) ? b.num : 0;
        return factor * (av - bv);
      }
      return factor * ES_COLLATOR.compare(a.raw, b.raw);
    });

    const moveNode = (tbody as any).moveBefore
      ? (row: HTMLTableRowElement) => (tbody as any).moveBefore(row, null)
      : (row: HTMLTableRowElement) => tbody.appendChild(row);

    for (const item of keyed) {
      moveNode(item.row);
    }

    if (statusEl) {
      const dirLabel = direction === 'ascending' ? 'ascendente' : 'descendente';
      statusEl.textContent = `Ordenado por ${button.textContent?.trim() || 'columna'}, orden ${dirLabel}, ${rows.length} filas.`;
    }
  };

  table.addEventListener('command', (event: Event) => {
    const cmdEvent = event as Event & { command?: string; source?: Element };
    if (cmdEvent.command === '--sort' && cmdEvent.source instanceof HTMLButtonElement) {
      sortBy(cmdEvent.source);
    }
  });

  if (!('commandForElement' in HTMLButtonElement.prototype)) {
    table.addEventListener('click', (event) => {
      const target = event.target;
      if (!(target instanceof Element)) return;
      const btn = target.closest('th button[command="--sort"]');
      if (btn instanceof HTMLButtonElement) {
        sortBy(btn);
      }
    });
  }
}

export function escapeHtml(value: unknown): string {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}
