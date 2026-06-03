CREATE TABLE IF NOT EXISTS fusion_tables (
    table_name TEXT PRIMARY KEY,
    module TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fusion_columns (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT NOT NULL,
    column_name TEXT NOT NULL,
    datatype TEXT NOT NULL,
    meaning TEXT NOT NULL,
    FOREIGN KEY (table_name) REFERENCES fusion_tables(table_name)
);

CREATE TABLE IF NOT EXISTS fusion_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_table TEXT NOT NULL,
    child_table TEXT NOT NULL,
    join_condition TEXT NOT NULL,
    FOREIGN KEY (parent_table) REFERENCES fusion_tables(table_name),
    FOREIGN KEY (child_table) REFERENCES fusion_tables(table_name)
);

CREATE TABLE IF NOT EXISTS business_synonyms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_term TEXT NOT NULL,
    sql_condition TEXT NOT NULL,
    module TEXT
);
