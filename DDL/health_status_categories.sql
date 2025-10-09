-- Health status categories
CREATE TABLE health_status_categories (
    health_score INTEGER PRIMARY KEY NOT NULL,
    status_name TEXT NOT NULL,
    description TEXT NOT NULL
);
