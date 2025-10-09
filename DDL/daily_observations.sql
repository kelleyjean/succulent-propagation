-- Daily observations
CREATE TABLE daily_observations (
    observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    specimen_id TEXT NOT NULL,
    observation_date TEXT NOT NULL,
    days_since_start INTEGER,
    root_status TEXT,
    rosette_status TEXT,
    mother_leaf_status TEXT,
    overall_health INTEGER,
    substrate_change TEXT,
    photo_taken TEXT,
    notes TEXT,
    FOREIGN KEY (specimen_id) REFERENCES specimens(specimen_id),
    FOREIGN KEY (overall_health) REFERENCES health_status_categories(health_score)
);