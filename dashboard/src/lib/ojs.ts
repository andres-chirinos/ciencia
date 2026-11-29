import * as Plot from '@observablehq/plot';
import * as d3 from 'd3';

export interface SummaryPayload {
  kpis?: Record<string, any>;
  annual_trends?: Array<Record<string, any>>;
  institutions?: Array<Record<string, any>>;
  collaborations?: Array<Record<string, any>>;
  topics?: Array<Record<string, any>>;
  recent_works?: Array<Record<string, any>>;
  top_cited_works?: Array<Record<string, any>>;
  sources_coverage?: Array<Record<string, any>>;
  provenance?: Record<string, any>;
}

const cellStates = new Map<string, Record<string, any>>();
let summaryCache: { mode: 'api' | 'static'; data: SummaryPayload } | null = null;
let summaryPromise: Promise<{ mode: 'api' | 'static'; data: SummaryPayload }> | null = null;

export function esc(value: unknown): string {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function safeHttpUrl(url: unknown): string | null {
  if (!url || typeof url !== 'string') return null;
  const trimmed = url.trim();
  return /^https?:\/\//i.test(trimmed) ? trimmed : null;
}

export interface WorkLinks {
  doiUrl: string | null;
  openalexUrl: string | null;
  pdfUrl: string | null;
  googleUrl: string | null;
  scholarUrl: string | null;
}

export function buildWorkLinks(w: Record<string, any>): WorkLinks {
  const title = String(w.title || w.id || '').trim();

  let cleanDoi = String(w.doi || '').trim();
  cleanDoi = cleanDoi
    .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, '')
    .replace(/^doi:\s*/i, '')
    .trim();
  const doiUrl = /^10\.\d{4,9}\/\S+$/.test(cleanDoi)
    ? `https://doi.org/${encodeURI(cleanDoi)}`
    : null;

  const rawOa = `${String(w.openalex_id || '').trim()} ${String(w.id || '').trim()}`;
  const widMatch = rawOa.match(/\b(W\d+)\b/i);
  const openalexUrl = widMatch
    ? `https://openalex.org/${widMatch[1].toUpperCase()}`
    : title
      ? `https://openalex.org/works?page=1&filter=default.search:${encodeURIComponent(title)}`
      : null;

  const rawPdf = safeHttpUrl(w.oa_url);
  const pdfUrl =
    rawPdf &&
    rawPdf !== doiUrl &&
    rawPdf !== openalexUrl &&
    !/openalex\.org\/works\//i.test(rawPdf)
      ? rawPdf
      : null;

  const googleUrl = title
    ? `https://www.google.com/search?q=${encodeURIComponent('"' + title + '"')}`
    : null;
  const scholarUrl = title
    ? `https://scholar.google.com/scholar?q=${encodeURIComponent(title)}`
    : null;

  return { doiUrl, openalexUrl, pdfUrl, googleUrl, scholarUrl };
}

export function fmtNum(value: unknown): string {
  const num = Number(value ?? 0);
  return Number.isFinite(num) ? num.toLocaleString('es-BO') : '0';
}

export function fmtPct(value: unknown): string {
  const num = Number(value ?? 0);
  const pct = num <= 1 && num > 0 ? num * 100 : num;
  return `${pct.toFixed(1)}%`;
}

export function splitSemi(val: unknown): string[] {
  if (Array.isArray(val)) return val.map((x) => String(x).trim()).filter(Boolean);
  if (typeof val === 'string') return val.split(';').map((x) => x.trim()).filter(Boolean);
  return [];
}

function decodeBase64Utf8(b64: string): string {
  try {
    return decodeURIComponent(escape(atob(b64)));
  } catch {
    return atob(b64);
  }
}

export function getAppBase(): string {
  if (typeof document === 'undefined') return '/';
  const raw = document.querySelector('meta[name="app-base"]')?.getAttribute('content') || '/';
  const trimmed = raw.trim();
  if (!trimmed || trimmed === '/') return '/';
  const withLead = trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
  return withLead.endsWith('/') ? withLead : `${withLead}/`;
}

export function appUrl(path: string): string {
  const base = getAppBase();
  const clean = path.replace(/^\//, '');
  return clean ? `${base}${clean}` : base;
}

export async function loadSummaryData(): Promise<{ mode: 'api' | 'static'; data: SummaryPayload }> {
  if (summaryCache) return summaryCache;
  if (summaryPromise) return summaryPromise;

  summaryPromise = (async () => {
    let mode: 'api' | 'static' = 'api';
    let data: SummaryPayload = {};
    try {
      const res = await fetch('/api/summary', { headers: { Accept: 'application/json' } });
      const ct = (res.headers.get('content-type') || '').toLowerCase();
      if (!res.ok || !ct.includes('application/json')) throw new Error(`HTTP ${res.status}`);
      data = await res.json();
    } catch {
      mode = 'static';
      try {
        const res = await fetch(appUrl('/data/dashboard_summary.json'), { headers: { Accept: 'application/json' } });
        if (res.ok) {
          data = await res.json();
        }
      } catch {
        data = {};
      }
    }

    summaryCache = { mode, data };
    const statusEl = document.getElementById('conn-status');
    if (statusEl) {
      statusEl.textContent = mode === 'api' ? 'API' : 'Estático';
    }
    const provEl = document.getElementById('footer-provenance');
    if (provEl) {
      const prov = data.provenance || {};
      const dMode = prov.data_mode || 'baseline_curated';
      const genAt = prov.generated_at ? ` · ${prov.generated_at}` : '';
      provEl.textContent = `${mode === 'api' ? 'API' : 'Snapshot'} · ${dMode}${genAt}`;
    }
    return summaryCache;
  })();

  return summaryPromise;
}

async function executeCell(cell: HTMLElement, summary: SummaryPayload): Promise<void> {
  const id = cell.getAttribute('data-ojs-id') || '';
  const rawB64 = cell.getAttribute('data-ojs-code') || '';
  const outputEl = cell.querySelector<HTMLElement>('.ojs-output');
  if (!rawB64 || !outputEl) return;

  const sourceEl = cell.querySelector<HTMLElement>('.ojs-source');
  const toggleBtn = cell.querySelector<HTMLButtonElement>('.ojs-toggle-code');
  if (toggleBtn && toggleBtn.dataset.bound !== 'true') {
    toggleBtn.dataset.bound = 'true';
    toggleBtn.addEventListener('click', () => {
      const hidden = sourceEl ? sourceEl.hasAttribute('hidden') : true;
      if (sourceEl) {
        if (hidden) sourceEl.removeAttribute('hidden');
        else sourceEl.setAttribute('hidden', '');
      }
      toggleBtn.textContent = hidden ? 'Ocultar' : 'Código';
    });
  }

  try {
    let runCode = decodeBase64Utf8(rawB64).trim();
    if (!/\breturn\b/.test(runCode)) {
      const lines = runCode.split('\n');
      const lastIdx = lines.findLastIndex((l) => l.trim() && !l.trim().startsWith('//'));
      if (lastIdx !== -1) {
        lines[lastIdx] = 'return ' + lines[lastIdx];
        runCode = lines.join('\n');
      }
    }

    const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
    const runner = new AsyncFunction('Plot', 'd3', 'summary', 'state', 'container', 'width', runCode);
    const cellState = cellStates.get(id) || {};
    const rectWidth = outputEl.getBoundingClientRect().width;
    const width = Math.max(280, Math.floor(rectWidth || outputEl.clientWidth || 960));
    const result = await runner(Plot, d3, summary, cellState, outputEl, width);

    outputEl.innerHTML = '';
    if (result instanceof HTMLElement || result instanceof SVGElement) {
      outputEl.appendChild(result);
    } else if (result !== undefined && result !== null) {
      const pre = document.createElement('pre');
      pre.textContent = typeof result === 'object' ? JSON.stringify(result, null, 2) : String(result);
      outputEl.appendChild(pre);
    }
  } catch (err: any) {
    outputEl.innerHTML = `<div class="empty-note">Error OJS: ${esc(err?.message || String(err))}</div>`;
  }
}

let resizeBound = false;

export async function initOjsCells(): Promise<void> {
  const cells = document.querySelectorAll<HTMLElement>('[data-ojs-cell="true"]');
  if (!cells.length) return;
  const { data } = await loadSummaryData();
  for (const cell of cells) {
    if (cell.dataset.initialized === 'true') continue;
    cell.dataset.initialized = 'true';
    await executeCell(cell, data);
  }
  if (!resizeBound && typeof window !== 'undefined') {
    resizeBound = true;
    let resizeTimer: number | undefined;
    window.addEventListener('resize', () => {
      if (resizeTimer !== undefined) window.clearTimeout(resizeTimer);
      resizeTimer = window.setTimeout(async () => {
        const { data: latest } = await loadSummaryData();
        const activeCells = document.querySelectorAll<HTMLElement>('[data-ojs-cell="true"]');
        for (const c of activeCells) {
          await executeCell(c, latest);
        }
      }, 160);
    });
  }
}

export async function updateOjsCell(id: string, patch: Record<string, any>): Promise<void> {
  const prev = cellStates.get(id) || {};
  cellStates.set(id, { ...prev, ...patch });
  const cell = document.querySelector<HTMLElement>(`[data-ojs-cell="true"][data-ojs-id="${id}"]`);
  if (!cell) return;
  const { data } = await loadSummaryData();
  await executeCell(cell, data);
}
