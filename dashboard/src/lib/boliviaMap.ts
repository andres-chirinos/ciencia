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

type Position = [number, number];
type Ring = Position[];

interface DeptFeature {
  type: 'Feature';
  properties: { codigo_ine: string; departamento: string; sigla: string; centroid?: Position };
  geometry:
    | { type: 'Polygon'; coordinates: Ring[] }
    | { type: 'MultiPolygon'; coordinates: Ring[][] };
}

interface DeptFeatureCollection {
  type: 'FeatureCollection';
  features: DeptFeature[];
}

function ringSignedArea(ring: Ring): number {
  let area = 0;
  for (let i = 0; i < ring.length - 1; i++) {
    const [x1, y1] = ring[i];
    const [x2, y2] = ring[i + 1];
    area += x1 * y2 - x2 * y1;
  }
  return area / 2;
}

/**
 * d3-geo expects spherical clockwise exterior rings (negative planar shoelace
 * area in lon/lat) and counter-clockwise holes — the inverse of RFC 7946.
 */
function rewindRingsForD3(rings: Ring[]): Ring[] {
  return rings.map((ring, idx) => {
    const area = ringSignedArea(ring);
    const shouldBeClockwise = idx === 0;
    if ((shouldBeClockwise && area > 0) || (!shouldBeClockwise && area < 0)) {
      return [...ring].reverse();
    }
    return ring;
  });
}

function rewindForD3(fc: DeptFeatureCollection): DeptFeatureCollection {
  return {
    type: 'FeatureCollection',
    features: fc.features.map((feat) => {
      if (feat.geometry.type === 'Polygon') {
        return {
          ...feat,
          geometry: {
            type: 'Polygon',
            coordinates: rewindRingsForD3(feat.geometry.coordinates),
          },
        };
      }
      return {
        ...feat,
        geometry: {
          type: 'MultiPolygon',
          coordinates: feat.geometry.coordinates.map((poly) => rewindRingsForD3(poly)),
        },
      };
    }),
  };
}

const BOLIVIA_D3_GEOJSON: DeptFeatureCollection = rewindForD3(
  boliviaDeptos as unknown as DeptFeatureCollection
);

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
    BOLIVIA_D3_GEOJSON as any
  );
  const pathGen = d3.geoPath(projection);

  const features = BOLIVIA_D3_GEOJSON.features;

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
