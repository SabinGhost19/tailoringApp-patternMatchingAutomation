CREATE TABLE IF NOT EXISTS persons (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nume        TEXT NOT NULL,
    -- Veston (jacket) measurements; talie/sold/bust are half-values (1/2)
    v_bust      REAL,
    v_lat_sp    REAL,
    v_talie     REAL,
    v_sold      REAL,
    v_lg_mi_sp  REAL,
    v_biceps    REAL,
    v_lg_maneca REAL,
    -- Pantaloni (trousers) measurements; talie/sold are half-values (1/2)
    p_pulpa     REAL,
    p_sold      REAL,
    p_talie     REAL,
    p_lg_pant   REAL,
    -- Reference
    vst         TEXT,
    pnt         TEXT,
    jacket_file TEXT,
    pants_file  TEXT,
    note        TEXT,
    created_at  TEXT DEFAULT (datetime('now')),
    updated_at  TEXT DEFAULT (datetime('now'))
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_persons_nume ON persons(nume);
