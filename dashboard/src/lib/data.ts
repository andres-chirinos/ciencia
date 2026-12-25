/**
 * Offline-first local data loader, modal dialog light-dismiss fallback,
 * CSV export helper, and Modern Web Guidance accessible sortable table enhancer.
 */

export interface DeptDisciplineRow {
  codigo_ine_dep: string;
  department: string;
  sigla: string;
  field_id: string;
  field_name: string;
  works_count: number;
  oa_works_count: number;
  oa_rate: number;
  cited_by_count: number;
  institutions_count: number;
  dept_share_pct: number;
  rca_index: number;
}

export interface InstDisciplineRow {
  institution_id: string;
  short_name: string;
  codigo_ine_dep: string;
  department: string;
  field_id: string;
  field_name: string;
  works_count: number;
  oa_works_count: number;
  oa_rate: number;
  cited_by_count: number;
  inst_share_pct: number;
}

export interface InstCollaborationRow {
  institution_id: string;
  short_name: string;
  codigo_ine_dep: string;
  department: string;
  country_code: string;
  country_name: string;
  region_code: string;
  region: string;
  shared_works_count: number;
  oa_shared_works_count: number;
  oa_rate: number;
  cited_by_count: number;
  inst_collab_share_pct: number;
}

export interface SourceCoverageRow {
  source_code: string;
  source_label_es: string;
  source_role: string;
  harvest_status: string;
  works_total: number;
  unique_works_count: number;
  corroborated_works_count: number;
  corroboration_rate: number;
  oa_works_count: number;
  oa_rate: number;
  with_doi_pct: number;
  with_orcid_pct: number;
  last_harvest_at: string;
}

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
    corroborated_works_count?: number;
    corroboration_rate?: number;
    scielo_bolivia_works_count?: number;
    orcid_researchers_count?: number;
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
    orcid_researchers_count?: number;
  }>;
  dept_disciplines?: DeptDisciplineRow[];
  inst_disciplines?: InstDisciplineRow[];
  inst_collaborations?: InstCollaborationRow[];
  source_coverage?: SourceCoverageRow[];
  oa_status_breakdown?: Array<{ code: string; label_es: string; works_count: number }>;
  recent_works: Array<Record<string, any>>;
  top_cited_works: Array<Record<string, any>>;
  provenance?: { generated_at?: string; sources?: string[] };
}

export interface WorkRecord {
  id: string;
  title: string;
  abstract: string;
  authors: string;
  institutions: string;
  primary_institution: string;
  primary_institution_id: string;
  department: string;
  codigo_ine_dep: string;
  countries: string;
  year: number;
  publication_date: string;
  venue: string;
  primary_topic: string;
  field_name: string;
  is_open_access: boolean;
  oa_status: string;
  oa_url: string;
  url: string;
  doi: string;
  cited_by_count: number;
  language: string;
  work_type: string;
  source: string;
  sources: string;
  sources_count: number;
  corroborated_sources: string;
  is_scielo_bolivia: boolean;
  funder_names: string;
  license: string;
  orcid_count: number;
}

export interface WorksPayload {
  count: number;
  works: WorkRecord[];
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

export function triggerCsvDownload(
  filename: string,
  columns: Array<{ key: string; label: string }>,
  rows: Array<Record<string, unknown>>
): void {
  const escapeCsv = (val: unknown): string => {
    const str = String(val ?? '');
    if (str.includes('"') || str.includes(',') || str.includes('\n') || str.includes('\r')) {
      return `"${str.replaceAll('"', '""')}"`;
    }
    return str;
  };
  const header = columns.map((c) => escapeCsv(c.label)).join(',');
  const body = rows
    .map((r) => columns.map((c) => escapeCsv(r[c.key])).join(','))
    .join('\n');
  const blob = new Blob([`${header}\n${body}\n`], { type: 'text/csv;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function escapeHtml(value: unknown): string {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}
