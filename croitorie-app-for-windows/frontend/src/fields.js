// Mirror of backend/fields.py FIELDS. Veston and pantaloni keep separate
// measurements (v_* / p_*); girths talie/sold/bust are half-values (1/2).
export const FIELDS = [
  { key: 'nume', label: 'Nume', kind: 'text', match: null, required: true },

  // Veston (jacket)
  { key: 'v_bust', label: '1/2 Bust', kind: 'number', match: 'veston', unit: 'cm', priority: true },
  { key: 'v_lat_sp', label: 'Lățime spate', kind: 'number', match: 'veston', unit: 'cm', priority: true },
  { key: 'v_talie', label: '1/2 Talie', kind: 'number', match: 'veston', unit: 'cm' },
  { key: 'v_sold', label: '1/2 Șold', kind: 'number', match: 'veston', unit: 'cm' },
  { key: 'v_lg_mi_sp', label: 'Lg. mijloc spate', kind: 'number', match: 'veston', unit: 'cm' },
  { key: 'v_biceps', label: 'Biceps', kind: 'number', match: 'veston', unit: 'cm' },
  { key: 'v_lg_maneca', label: 'Lg. mânecă', kind: 'number', match: 'veston', unit: 'cm' },

  // Pantaloni (trousers)
  { key: 'p_pulpa', label: 'Pulpă', kind: 'number', match: 'pantaloni', unit: 'cm', priority: true },
  { key: 'p_sold', label: '1/2 Șold', kind: 'number', match: 'pantaloni', unit: 'cm', priority: true },
  { key: 'p_talie', label: '1/2 Talie', kind: 'number', match: 'pantaloni', unit: 'cm' },
  { key: 'p_lg_pant', label: 'Lg. pantalon', kind: 'number', match: 'pantaloni', unit: 'cm' },

  // Reference / files
  { key: 'vst', label: 'Mărime veston', kind: 'text', match: null },
  { key: 'pnt', label: 'Mărime pantaloni', kind: 'text', match: null },
  { key: 'jacket_file', label: 'Fișier veston (.gemx)', kind: 'text', match: null },
  { key: 'pants_file', label: 'Fișier pantaloni (.gemx)', kind: 'text', match: null },
  { key: 'note', label: 'Observații', kind: 'text', match: null },
]

export const FIELD_BY_KEY = Object.fromEntries(FIELDS.map((f) => [f.key, f]))

export const vestonFields = FIELDS.filter((f) => f.match === 'veston')
export const pantaloniFields = FIELDS.filter((f) => f.match === 'pantaloni')

// Grouping of measurements for the read-only detail view.
export const MEASUREMENT_GROUPS = [
  { title: 'Veston', keys: ['v_bust', 'v_lat_sp', 'v_talie', 'v_sold', 'v_lg_mi_sp', 'v_biceps', 'v_lg_maneca'] },
  { title: 'Pantaloni', keys: ['p_pulpa', 'p_sold', 'p_talie', 'p_lg_pant'] },
]

// Grouping for the add/edit person form.
export const FORM_GROUPS = [
  { title: 'Identitate', keys: ['nume'] },
  { title: 'Măsurători veston', keys: ['v_bust', 'v_lat_sp', 'v_talie', 'v_sold', 'v_lg_mi_sp', 'v_biceps', 'v_lg_maneca'] },
  { title: 'Măsurători pantaloni', keys: ['p_pulpa', 'p_sold', 'p_talie', 'p_lg_pant'] },
  { title: 'Coduri și fișiere', keys: ['vst', 'pnt', 'jacket_file', 'pants_file'] },
  { title: 'Observații', keys: ['note'] },
]
