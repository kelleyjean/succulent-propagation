-- Synonyms table
CREATE TABLE succulent_synonyms (
    synonym_id INTEGER PRIMARY KEY AUTOINCREMENT,
    succulent_id TEXT NOT NULL,
    synonym_name TEXT NOT NULL,
    synonym_author TEXT,
    FOREIGN KEY (succulent_id) REFERENCES succulent_reference(succulent_id)
);