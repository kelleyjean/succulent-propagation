-- Propagation details table
CREATE TABLE propagation_details (
    propagation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    succulent_id TEXT UNIQUE NOT NULL,
    leaf_propagation TEXT,
    stem_propagation TEXT,
    offset_propagation TEXT,
    division_propagation TEXT,
    seed_propagation TEXT,
    success_rate TEXT,
    time_to_root_days INTEGER,
    time_to_establishment_days INTEGER,
    best_season TEXT,
    difficulty_level TEXT,
    callusing_required TEXT,
    rooting_hormone_beneficial TEXT,
    special_requirements TEXT,
    etl_create_date TEXT NOT NULL,
    etl_update_date TEXT,
    FOREIGN KEY (succulent_id) REFERENCES succulent_reference(succulent_id)
);