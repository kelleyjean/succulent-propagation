CREATE TABLE experimental_parent_plants (
    parent_plant_id TEXT PRIMARY KEY NOT NULL,
    succulent_id TEXT NOT NULL,
    health_status_id INTEGER,
	date_obtained TEXT,
    date_selected_for_experiment TEXT,
    notes TEXT,
	etl_create_date TEXT
);