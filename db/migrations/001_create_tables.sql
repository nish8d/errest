CREATE TABLE IF NOT EXISTS weapons (
    id                  TEXT PRIMARY KEY,
    name                TEXT NOT NULL,
    image               TEXT,
    description         TEXT,
    category            TEXT,
    weight              NUMERIC,
    attack              JSONB,
    defence             JSONB,
    scales_with         JSONB,
    required_attributes JSONB
);

CREATE TABLE IF NOT EXISTS armors (
    id           TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    image        TEXT,
    description  TEXT,
    category     TEXT,
    weight       NUMERIC,
    dmg_negation JSONB,
    resistance   JSONB
);

CREATE TABLE IF NOT EXISTS shields (
    id                  TEXT PRIMARY KEY,
    name                TEXT NOT NULL,
    image               TEXT,
    description         TEXT,
    category            TEXT,
    weight              NUMERIC,
    attack              JSONB,
    defence             JSONB,
    scales_with         JSONB,
    required_attributes JSONB
);

CREATE TABLE IF NOT EXISTS ammos (
    id           TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    image        TEXT,
    description  TEXT,
    type         TEXT,
    attack_power JSONB,
    passive      TEXT
);

CREATE TABLE IF NOT EXISTS bosses (
    id            TEXT PRIMARY KEY,
    name          TEXT NOT NULL,
    image         TEXT,
    region        TEXT,
    description   TEXT,
    location      TEXT,
    drops         JSONB,
    health_points TEXT
);

CREATE TABLE IF NOT EXISTS locations (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    region      TEXT,
    description TEXT
);

CREATE TABLE IF NOT EXISTS sorceries (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    type        TEXT,
    cost        INTEGER,
    slots       INTEGER,
    effects     TEXT,
    requires    JSONB
);

CREATE TABLE IF NOT EXISTS incantations (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    type        TEXT,
    cost        INTEGER,
    slots       INTEGER,
    effects     TEXT,
    requires    JSONB
);

CREATE TABLE IF NOT EXISTS items (
    id           TEXT PRIMARY KEY,
    name         TEXT NOT NULL,
    image        TEXT,
    description  TEXT,
    type         TEXT,
    effect       TEXT,
    obtained_from TEXT
);

CREATE TABLE IF NOT EXISTS talismans (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    effect      TEXT
);

CREATE TABLE IF NOT EXISTS ashes (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    affinity    TEXT,
    skill       TEXT
);

CREATE TABLE IF NOT EXISTS spirits (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    fp_cost     INTEGER,
    hp_cost     INTEGER,
    effect      TEXT
);

CREATE TABLE IF NOT EXISTS classes (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    stats       JSONB
);

CREATE TABLE IF NOT EXISTS npcs (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    quote       TEXT,
    location    TEXT,
    role        TEXT
);

CREATE TABLE IF NOT EXISTS creatures (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    image       TEXT,
    description TEXT,
    location    TEXT,
    drops       JSONB
);
