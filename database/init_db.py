import sqlite3
import os

DB_PATH = 'fusion_metadata.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Run metadata_tables.sql
    with open('metadata_tables.sql', 'r') as f:
        schema_script = f.read()
    cursor.executescript(schema_script)
    print("Schema created.")

    # Check if data exists
    cursor.execute("SELECT COUNT(*) FROM fusion_tables")
    if cursor.fetchone()[0] == 0:
        with open('seed_data.sql', 'r') as f:
            seed_script = f.read()
        cursor.executescript(seed_script)
        print("Seed data inserted.")
    else:
        print("Data already exists. Skipping seed.")

    conn.commit()
    conn.close()
    print("Database initialization complete.")

if __name__ == '__main__':
    init_db()
