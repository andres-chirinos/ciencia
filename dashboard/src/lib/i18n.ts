/**
 * Spanish display labels for the public editorial interface.
 * Raw codes remain untouched inside downloadable CSV files.
 */

const COUNTRY_ES: Record<string, string> = {
  'United States': 'Estados Unidos',
  US: 'Estados Unidos',
  'United Kingdom': 'Reino Unido',
  GB: 'Reino Unido',
  Germany: 'Alemania',
  DE: 'Alemania',
  Brazil: 'Brasil',
  BR: 'Brasil',
  France: 'Francia',
  FR: 'Francia',
  Spain: 'España',
  ES: 'España',
  Switzerland: 'Suiza',
  CH: 'Suiza',
  Sweden: 'Suecia',
  SE: 'Suecia',
  Belgium: 'Bélgica',
  BE: 'Bélgica',
  Italy: 'Italia',
  IT: 'Italia',
  Netherlands: 'Países Bajos',
  NL: 'Países Bajos',
  Canada: 'Canadá',
  CA: 'Canadá',
  Australia: 'Australia',
  AU: 'Australia',
  Mexico: 'México',
  MX: 'México',
  Peru: 'Perú',
  PE: 'Perú',
  Kenya: 'Kenia',
  KE: 'Kenia',
  Colombia: 'Colombia',
  CO: 'Colombia',
  Venezuela: 'Venezuela',
  VE: 'Venezuela',
  Georgia: 'Georgia',
  GE: 'Georgia',
  Chile: 'Chile',
  CL: 'Chile',
  Ecuador: 'Ecuador',
  EC: 'Ecuador',
  Argentina: 'Argentina',
  AR: 'Argentina',
  Japan: 'Japón',
  JP: 'Japón',
  Paraguay: 'Paraguay',
  PY: 'Paraguay',
  China: 'China',
  CN: 'China',
  Uruguay: 'Uruguay',
  UY: 'Uruguay',
  Bolivia: 'Bolivia',
  BO: 'Bolivia',
  Portugal: 'Portugal',
  PT: 'Portugal',
  India: 'India',
  IN: 'India',
  Austria: 'Austria',
  AT: 'Austria',
  Norway: 'Noruega',
  NO: 'Noruega',
  Denmark: 'Dinamarca',
  DK: 'Dinamarca',
  Finland: 'Finlandia',
  FI: 'Finlandia',
  Poland: 'Polonia',
  PL: 'Polonia',
  'South Africa': 'Sudáfrica',
  ZA: 'Sudáfrica',
  'South Korea': 'Corea del Sur',
  KR: 'Corea del Sur',
};

const DISCIPLINE_ES: Record<string, string> = {
  'Agricultural and Biological Sciences': 'Ciencias Agrícolas y Biológicas',
  'Arts and Humanities': 'Artes y Humanidades',
  'Biochemistry, Genetics and Molecular Biology': 'Bioquímica y Genética',
  'Business, Management and Accounting': 'Administración y Gestión',
  'Chemical Engineering': 'Ingeniería Química',
  Chemistry: 'Química',
  'Computer Science': 'Ciencias de la Computación',
  'Decision Sciences': 'Ciencias de la Decisión',
  'Earth and Planetary Sciences': 'Ciencias de la Tierra',
  'Economics, Econometrics and Finance': 'Economía y Finanzas',
  Energy: 'Energía',
  Engineering: 'Ingeniería',
  'Environmental Science': 'Ciencias Ambientales',
  'Immunology and Microbiology': 'Inmunología y Microbiología',
  'Materials Science': 'Ciencia de Materiales',
  Mathematics: 'Matemáticas',
  Medicine: 'Medicina',
  Neuroscience: 'Neurociencia',
  Nursing: 'Enfermería',
  'Pharmacology, Toxicology and Pharmaceutics': 'Farmacología y Toxicología',
  'Physics and Astronomy': 'Física y Astronomía',
  Psychology: 'Psicología',
  'Social Sciences': 'Ciencias Sociales',
  Veterinary: 'Medicina Veterinaria',
  Dentistry: 'Odontología',
  'Health Professions': 'Profesiones de la Salud',
};

const OA_STATUS_ES: Record<string, string> = {
  diamond: 'Diamante',
  gold: 'Dorado',
  green: 'Verde',
  hybrid: 'Híbrido',
  bronze: 'Bronce',
  closed: 'Cerrado',
};

const INSTITUTION_TYPE_ES: Record<string, string> = {
  education: 'Universidad',
  government: 'Estatal',
  archive: 'Museo',
  other: 'Centro',
};

const WORK_TYPE_ES: Record<string, string> = {
  article: 'Artículo',
  preprint: 'Preimpresión',
  review: 'Revisión',
  editorial: 'Editorial',
  book: 'Libro',
  'book-chapter': 'Capítulo',
  'book-review': 'Reseña',
  report: 'Informe',
  dataset: 'Conjunto',
  'conference-paper': 'Ponencia',
  dissertation: 'Tesis',
};

const SOURCE_ES: Record<string, string> = {
  openalex: 'OpenAlex',
  crossref: 'Crossref',
  europepmc: 'Europe PMC',
  scielo: 'SciELO Bolivia',
  arxiv: 'arXiv',
  semantic_scholar: 'Semantic Scholar',
  orcid: 'Registro de autoría',
};

const SOURCE_ROLE_ES: Record<string, string> = {
  primary_index: 'Índice principal',
  doi_metadata: 'Metadatos editoriales',
  biomedical: 'Ciencias biomédicas',
  regional_journal: 'Revistas nacionales',
  preprint: 'Preimpresiones',
  citation_graph: 'Red de citaciones',
  researcher_registry: 'Perfiles de autoría',
};

const LICENSE_ES: Record<string, string> = {
  'cc-by': 'CC BY',
  'cc-by-4.0': 'CC BY 4.0',
  'cc-by-nc': 'CC BY-NC',
  'cc-by-nc-4.0': 'CC BY-NC 4.0',
  'cc-by-sa': 'CC BY-SA',
  'cc-by-nd': 'CC BY-ND',
  'cc-by-nc-nd': 'CC BY-NC-ND',
  'cc-by-nc-sa': 'CC BY-NC-SA',
  cc0: 'CC0',
};

export function countryLabel(nameOrCode: string): string {
  const key = String(nameOrCode || '').trim();
  return COUNTRY_ES[key] || COUNTRY_ES[key.toUpperCase()] || key;
}

export function disciplineLabel(name: string): string {
  const key = String(name || '').trim();
  return DISCIPLINE_ES[key] || key;
}

export function departmentLabel(name: string): string {
  const key = String(name || '').trim();
  if (!key || key === 'Bolivia') return 'Cobertura nacional';
  return key;
}

export function oaStatusLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  return OA_STATUS_ES[key] || key;
}

export function institutionTypeLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  return INSTITUTION_TYPE_ES[key] || key;
}

export function workTypeLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  return WORK_TYPE_ES[key] || key;
}

export function sourceLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  return SOURCE_ES[key] || code;
}

export function sourceRoleLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  return SOURCE_ROLE_ES[key] || code;
}

export function licenseLabel(code: string): string {
  const key = String(code || '').trim().toLowerCase();
  if (!key) return '';
  return LICENSE_ES[key] || key.toUpperCase();
}

const NUM_FMT = new Intl.NumberFormat('es-BO');
const DEC_FMT = new Intl.NumberFormat('es-BO', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const DEC2_FMT = new Intl.NumberFormat('es-BO', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

export function formatInt(value: number | string | null | undefined): string {
  const n = Number(value);
  return Number.isFinite(n) ? NUM_FMT.format(Math.round(n)) : '0';
}

export function formatPct(value: number | string | null | undefined): string {
  const n = Number(value);
  return Number.isFinite(n) ? `${DEC_FMT.format(n)}%` : '0,0%';
}

export function formatDecimal(value: number | string | null | undefined): string {
  const n = Number(value);
  return Number.isFinite(n) ? DEC_FMT.format(n) : '0,0';
}

export function formatIndex(value: number | string | null | undefined): string {
  const n = Number(value);
  return Number.isFinite(n) ? DEC2_FMT.format(n) : '0,00';
}
