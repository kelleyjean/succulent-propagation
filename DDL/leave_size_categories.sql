-- Leaf size categories
CREATE TABLE leaf_size_categories (
    size_category TEXT PRIMARY KEY NOT NULL,
    min_length_cm REAL NOT NULL,
    max_length_cm REAL,
    description TEXT
);