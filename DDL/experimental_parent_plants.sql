-- Experimental parent plants
CREATE TABLE experimental_parent_plants (
    parent_plant_id TEXT PRIMARY KEY NOT NULL,
    succulent_id TEXT NOT NULL,
    plant_name TEXT,
    health_status_at_start INTEGER,
    size_at_start TEXT,
    date_selected_for_experiment TEXT,
    location_during_experiment TEXT,
    notes TEXT,
    FOREIGN KEY (succulent_id) REFERENCES succulent_reference(succulent_id),
    FOREIGN KEY (health_status_at_start) REFERENCES health_status_categories(health_score)
);