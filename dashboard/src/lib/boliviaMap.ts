import * as d3 from 'd3';
import boliviaDeptos from '../data/bolivia-deptos.json';
import { formatInt } from './i18n';

export interface DeptMetric {
  codigo_ine: string;
  department: string;
  sigla: string;
  institutions_count: number;
  works_count: number;
  oa_works_count: number;
  cited_by_count: number;
}

export interface MapOptions {
  container: HTMLElement;
  departments: DeptMetric[];
  selectedDepartment?: string;
  onSelect?: (department: string) => void;
}

const ZERO_FILL = '#F3F2EE';
const SCALE_COLORS = ['#DCE8F0', '#9DC0D7', '#538BB0', '#1D4E6E'];

function fillForValue(value: number, maxValue: number): string {
  if (value <= 0 || maxValue <= 0) return ZERO_FILL;
  const ratio = Math.log1p(value) / Math.log1p(maxValue);
  if (ratio < 0.28) return SCALE_COLORS[0];
  if (ratio < 0.56) return SCALE_COLORS[1];
  if (ratio < 0.82) return SCALE_COLORS[2];
  return SCALE_COLORS[3];
}

/**
 * Render an offline 9-department Bolivia choropleth map using bundled GeoJSON
 * and d3.geoMercator(), with accessible interactive buttons for each department.
 */
export function renderBoliviaMap({
  container,
  departments,
  selectedDepartment = '',
  onSelect,
}: MapOptions): void {
  const byName = new Map<string, DeptMetric>();
  for (const dep of departments) {
    byName.set(dep.department, dep);
  }

  const maxWorks = Math.max(1, ...departments.map((d) => Number(d.works_count || 0)));

  const width = 380;
  const height = 400;
  const projection = d3.geoMercator().fitExtent(
    [
      [14, 14],
      [width - 14, height - 14],
    ],
    boliviaDeptos as any
  );
  const pathGen = d3.geoPath(projection);

  const features = (boliviaDeptos as any).features as Array<{
    properties: { codigo_ine: string; departamento: string; sigla: string };
  }>;

  container.innerHTML = '';
  const wrap = document.createElement('div');
  wrap.className = 'map-wrap';

  const svgNs = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNs, 'svg');
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
  svg.setAttribute('class', 'map-svg');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', 'Mapa departamental de publicaciones científicas en Bolivia');

  for (const feat of features) {
    const depName = feat.properties.departamento;
    const metric = byName.get(depName) || {
      codigo_ine: feat.properties.codigo_ine,
      department: depName,
      sigla: feat.properties.sigla,
      institutions_count: 0,
      works_count: 0,
      oa_works_count: 0,
      cited_by_count: 0,
    };
    const pathEl = document.createElementNS(svgNs, 'path');
    const dAttr = pathGen(feat as any) || '';
    pathEl.setAttribute('d', dAttr);
    pathEl.setAttribute('class', 'map-dept');
    pathEl.setAttribute('fill', fillForValue(metric.works_count, maxWorks));
    pathEl.setAttribute('data-dept', depName);
    pathEl.setAttribute('tabindex', '0');
    pathEl.setAttribute('role', 'button');
    pathEl.setAttribute('aria-pressed', selectedDepartment === depName ? 'true' : 'false');
    pathEl.setAttribute(
      'aria-label',
      `${depName}: ${formatInt(metric.works_count)} publicaciones, ${formatInt(metric.institutions_count)} instituciones`
    );

    const titleEl = document.createElementNS(svgNs, 'title');
    titleEl.textContent = `${depName} — ${formatInt(metric.works_count)} publicaciones · ${formatInt(metric.institutions_count)} instituciones`;
    pathEl.appendChild(titleEl);

    const triggerSelect = () => {
      if (!onSelect) return;
      onSelect(selectedDepartment === depName ? '' : depName);
    };
    pathEl.addEventListener('click', triggerSelect);
    pathEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        triggerSelect();
      }
    });
    svg.appendChild(pathEl);
  }

  const legend = document.createElement('div');
  legend.className = 'map-legend';

  const ordered = [...departments].sort(
    (a, b) => b.works_count - a.works_count || a.department.localeCompare(b.department, 'es')
  );

  for (const dep of ordered) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'map-dept-row';
    btn.setAttribute('aria-pressed', selectedDepartment === dep.department ? 'true' : 'false');
    const color = fillForValue(dep.works_count, maxWorks);
    btn.innerHTML = `<span class="map-dept-name"><span class="map-swatch" style="background:${color}"></span><span>${dep.department}</span></span><span>${formatInt(dep.works_count)}</span>`;
    btn.addEventListener('click', () => {
      if (!onSelect) return;
      onSelect(selectedDepartment === dep.department ? '' : dep.department);
    });
    legend.appendChild(btn);
  }

  wrap.appendChild(svg);
  wrap.appendChild(legend);
  container.appendChild(wrap);
}
