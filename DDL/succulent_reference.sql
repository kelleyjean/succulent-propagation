-- Main succulent reference table
CREATE TABLE succulent_reference (
    succulent_id TEXT PRIMARY KEY NOT NULL,
    genus TEXT NOT NULL,
    species TEXT,
    subspecies TEXT,
    variety TEXT,
    cultivar TEXT,
    scientific_name TEXT NOT NULL,
    taxonomic_status TEXT,
    family TEXT,
    subfamily TEXT,
    growth_habit TEXT,
    typical_size_cm TEXT,
    native_range TEXT,
    notes TEXT,
    image_url TEXT,
    data_source TEXT,
    source_id TEXT,
    etl_create_date TEXT NOT NULL,
    etl_update_date TEXT
);