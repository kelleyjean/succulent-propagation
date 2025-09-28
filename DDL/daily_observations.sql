CREATE TABLE daily_observations (
    observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    specimen_id TEXT NOT NULL,
    observation_date TEXT NOT NULL,
    days_since_start INTEGER,
    root_status TEXT,
    rosette_status TEXT,
    mother_leaf_status TEXT,
    overall_health INTEGER,
    photo_taken TEXT,
    notes TEXT
);