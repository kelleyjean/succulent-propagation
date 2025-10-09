-- Common names table
CREATE TABLE succulent_common_names (
    common_name_id INTEGER PRIMARY KEY AUTOINCREMENT,
    succulent_id TEXT NOT NULL,
    common_name TEXT NOT NULL,
    language TEXT DEFAULT 'en',
    FOREIGN KEY (succulent_id) REFERENCES succulent_reference(succulent_id)
);