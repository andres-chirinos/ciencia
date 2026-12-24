/**
 * Spanish display labels for the public editorial interface.
 * Raw codes remain untouched inside downloadable CSV files.
 */

const COUNTRY_ES: Record<string, string> = {
  'United States': 'Estados Unidos',
  'United Kingdom': 'Reino Unido',
  Germany: 'Alemania',
  Brazil: 'Brasil',
  France: 'Francia',
  Spain: 'España',
  Switzerland: 'Suiza',
  Sweden: 'Suecia',
  Belgium: 'Bélgica',
  Italy: 'Italia',
  Canada: 'Canadá',
  Mexico: 'México',
  Peru: 'Perú',
  Kenya: 'Kenia',
  Colombia: 'Colombia',
  Venezuela: 'Venezuela',
  Georgia: 'Georgia',
  Chile: 'Chile',
  Ecuador: 'Ecuador',
  Argentina: 'Argentina',
};

const DISCIPLINE_ES: Record<string, string> = {
  'Social Sciences': 'Ciencias Sociales',
  'Agricultural and Biological Sciences': 'Ciencias Agrícolas y Biológicas',
  Medicine: 'Medicina',
  'Environmental Science': 'Ciencias Ambientales',
  'Arts and Humanities': 'Artes y Humanidades',
  'Business, Management and Accounting': 'Administración y Gestión',
  Engineering: 'Ingeniería',
  'Economics, Econometrics and Finance': 'Economía y Finanzas',
  Psychology: 'Psicología',
  'Earth and Planetary Sciences': 'Ciencias de la Tierra',
  'Computer Science': 'Ciencias de la Computación',
  Dentistry: 'Odontología',
  'Biochemistry, Genetics and Molecular Biology': 'Bioquímica y Genética',
  'Physics and Astronomy': 'Física y Astronomía',
  'Immunology and Microbiology': 'Inmunología y Microbiología',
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
  archive: 'Repositorio',
  other: 'Otra',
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

export function countryLabel(name: string): string {
  const key = String(name || '').trim();
  return COUNTRY_ES[key] || key;
}

export function disciplineLabel(name: string): string {
  const key = String(name || '').trim();
  return DISCIPLINE_ES[key] || key;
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

const NUM_FMT = new Intl.NumberFormat('es-BO');
const DEC_FMT = new Intl.NumberFormat('es-BO', {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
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
