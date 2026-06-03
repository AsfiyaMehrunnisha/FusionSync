import os
import sqlite3
from typing import List, Dict, Any

# Path to the SQLite database
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'database', 'fusion_metadata.db')

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_all_tables() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT table_name, module, description FROM fusion_tables")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_table_details(table_name: str) -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get columns
    cursor.execute("SELECT column_name, datatype, meaning FROM fusion_columns WHERE table_name = ?", (table_name,))
    columns = [dict(row) for row in cursor.fetchall()]
    
    # Get relationships where this table is involved
    cursor.execute("""
        SELECT parent_table, child_table, join_condition 
        FROM fusion_relationships 
        WHERE parent_table = ? OR child_table = ?
    """, (table_name, table_name))
    relationships = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    return {
        "table_name": table_name,
        "columns": columns,
        "relationships": relationships
    }

def get_synonyms() -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT business_term, sql_condition, module FROM business_synonyms")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
