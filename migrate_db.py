#!/usr/bin/env python3
"""
Migration script for input.db:
1. Backs up input.db to input_pre_migration.db
2. Recreates input_data table with correct column types and snake_case names
3. Preserves all existing data with proper type casting
"""
import sqlite3
import shutil
import os

DB_PATH = "input.db"
BACKUP_PATH = "input_pre_migration.db"

def main():
    # 1. Backup
    if os.path.exists(BACKUP_PATH):
        os.remove(BACKUP_PATH)
    shutil.copy2(DB_PATH, BACKUP_PATH)
    print(f"✓ Backed up {DB_PATH} → {BACKUP_PATH}")

    # 2. Connect and migrate
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")
    cursor = conn.cursor()

    # Create new table with correct schema
    cursor.execute("""
        CREATE TABLE input_data_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_in TEXT,
            date_out TEXT,
            days_on_job INTEGER,
            rig_name TEXT,
            well_name TEXT,
            job_number TEXT,
            client TEXT,
            well_type TEXT,
            section_size REAL,
            section_type TEXT,
            tool_category TEXT,
            specific_tool TEXT,
            service TEXT,
            reservoir TEXT,
            ddi REAL,
            notes TEXT
        )
    """)
    print("✓ Created input_data_new with correct schema")

    # Copy data with type casting
    cursor.execute("""
        INSERT INTO input_data_new (
            id, date_in, date_out, days_on_job,
            rig_name, well_name, job_number, client,
            well_type, section_size, section_type,
            tool_category, specific_tool, service,
            reservoir, ddi, notes
        )
        SELECT
            ID,
            DATE_IN,
            DATE_OUT,
            DAYS_ON_JOB,
            CAST(RIG_NAME AS TEXT),
            CAST(WELL_NAME AS TEXT),
            CAST(JOB_NUMBER AS TEXT),
            CAST(CLIENT AS TEXT),
            WELL_TYPE,
            CAST(SECTION AS REAL),
            SECTION_TYPE,
            CAST(TOOL AS TEXT),
            CAST(TOOL_NAME AS TEXT),
            CAST(SERVICE AS TEXT),
            CAST(RESERVOIR AS TEXT),
            DDI,
            NOTES
        FROM input_data
    """)
    rows = cursor.rowcount
    print(f"✓ Migrated {rows} rows")

    # Drop old, rename new
    cursor.execute("DROP TABLE input_data")
    cursor.execute("ALTER TABLE input_data_new RENAME TO input_data")
    print("✓ Swapped tables")

    conn.commit()
    conn.close()
    print("✓ Migration complete")

    # Verify
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(input_data)")
    for col in cursor.fetchall():
        print(f"  {col[1]}: {col[2]}")
    cursor.execute("SELECT * FROM input_data LIMIT 3")
    for row in cursor.fetchall():
        print(f"  {row}")
    conn.close()

if __name__ == "__main__":
    main()