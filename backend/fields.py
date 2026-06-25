"""Single source of truth for the person/measurement schema.

The matching baseline is the per-person Gemini CAD measurement tables
(``TABELE DIMENSIUNI/*.csv``). Veston and pantaloni keep separate measurements
(``v_*`` / ``p_*``) because their pattern values differ. Girth measurements
TALIE, SOLD and BUST are stored as half-values (1/2), exactly as in the CSVs.

Each field has:
  key      -- DB column name and JSON key
  label    -- Romanian label shown in the UI
  kind     -- "number" (measurement, stored as REAL) or "text"
  match    -- "veston", "pantaloni" or None (stored but not matched)
  unit     -- optional display unit (cm)
  priority -- True for measurements prioritised in matching/display
  required -- whether the field is mandatory on create
"""

FIELDS = [
    {"key": "nume",        "label": "Nume",              "kind": "text",   "match": None, "required": True},

    # --- Veston (jacket) — half-values for talie/sold/bust ---
    {"key": "v_bust",      "label": "1/2 Bust",          "kind": "number", "match": "veston", "unit": "cm", "priority": True},
    {"key": "v_lat_sp",    "label": "Lățime spate",      "kind": "number", "match": "veston", "unit": "cm", "priority": True},
    {"key": "v_talie",     "label": "1/2 Talie",         "kind": "number", "match": "veston", "unit": "cm"},
    {"key": "v_sold",      "label": "1/2 Șold",          "kind": "number", "match": "veston", "unit": "cm"},
    {"key": "v_lg_mi_sp",  "label": "Lg. mijloc spate",  "kind": "number", "match": "veston", "unit": "cm"},
    {"key": "v_biceps",    "label": "Biceps",            "kind": "number", "match": "veston", "unit": "cm"},
    {"key": "v_lg_maneca", "label": "Lg. mânecă",        "kind": "number", "match": "veston", "unit": "cm"},

    # --- Pantaloni (trousers) — half-values for talie/sold ---
    {"key": "p_pulpa",     "label": "Pulpă",             "kind": "number", "match": "pantaloni", "unit": "cm", "priority": True},
    {"key": "p_sold",      "label": "1/2 Șold",          "kind": "number", "match": "pantaloni", "unit": "cm", "priority": True},
    {"key": "p_talie",     "label": "1/2 Talie",         "kind": "number", "match": "pantaloni", "unit": "cm"},
    {"key": "p_lg_pant",   "label": "Lg. pantalon",      "kind": "number", "match": "pantaloni", "unit": "cm"},

    # --- Reference / files (not matched) ---
    {"key": "vst",         "label": "Mărime veston",     "kind": "text", "match": None},
    {"key": "pnt",         "label": "Mărime pantaloni",  "kind": "text", "match": None},
    {"key": "jacket_file", "label": "Fișier veston (.gemx)",   "kind": "text", "match": None},
    {"key": "pants_file",  "label": "Fișier pantaloni (.gemx)", "kind": "text", "match": None},
    {"key": "note",        "label": "Observații",        "kind": "text", "match": None},
]

# Writable columns (everything except the auto id / timestamps).
PERSON_COLUMNS = [f["key"] for f in FIELDS]
NUMERIC_FIELDS = [f["key"] for f in FIELDS if f["kind"] == "number"]
TEXT_FIELDS = [f["key"] for f in FIELDS if f["kind"] == "text"]
