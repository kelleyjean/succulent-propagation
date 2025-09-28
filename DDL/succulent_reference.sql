CREATE TABLE succulent_reference (
    succulent_id TEXT PRIMARY KEY NOT NULL,
    genus TEXT NOT NULL,
    family TEXT,
	species TEXT,
    common_name TEXT,
    expected_propagation_speed TEXT,
    growth_habit TEXT,
    notes TEXT,
	etl_create_date TEXT
);