import os
import sqlite3
import pandas as pd

INPUT_FOLDER = "data/cleaned" # where the cleaned files are
DB_PATH = "database/mlb_history.db" # where the SQLite database file will be created

def create_database_folder():
    os.makedirs("database", exist_ok=True)

def get_connection():
    try:
        # Connect to SQLite database
        conn = sqlite3.connect(DB_PATH)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        return None
# Get all cleaned CSV files
def get_csv_files():
    csv_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith("_cleaned.csv")]
    return csv_files
# Remove cleaned suffix from the file name
def get_table_name(file_name):
    table_name = file_name.replace("_cleaned.csv", "")
    return table_name

def import_stat_file(conn, file_name):
    print(f"Importing stat file: {file_name}")

    # Build the file path
    file_path = os.path.join(INPUT_FOLDER, file_name)

    df = pd.read_csv(file_path)

    # Get the table name
    table_name = get_table_name(file_name)

    # The last column is the metric column
    metric_col = df.columns[-1]
    metric_sql = metric_col.lower().replace(" ", "_")

    cursor = conn.cursor()

    # Drop the table if it already exists
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

    # Create table
    cursor.execute(f"""
        CREATE TABLE {table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Year INTEGER,
            League TEXT,
            Player TEXT,
            Team TEXT,
            {metric_sql} REAL
        )
    """)

    # Insert data
    for _, row in df.iterrows():
        cursor.execute(f"""
            INSERT INTO {table_name} (Year, League, Player, Team, {metric_sql})
            VALUES (?, ?, ?, ?, ?)
        """, (
            int(row["Year"]),
            row["League"],
            row["Player"],
            row["Team"],
            float(row[metric_col])
        ))

    print(f"Loaded: {file_name} -> {table_name}")

def import_events_file(conn, file_name):
    print(f"Importing events file: {file_name}")

    # Building the file path
    file_path = os.path.join(INPUT_FOLDER, file_name)

    df = pd.read_csv(file_path)

    table_name = get_table_name(file_name)
    cursor = conn.cursor()

    # Drop the table if it already exists
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

    # Create the events table
    cursor.execute(f"""
        CREATE TABLE {table_name} (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Year INTEGER,
            League TEXT,
            Section TEXT,
            Event_Text TEXT
        )
    """)

    # Insert data
    for _, row in df.iterrows():
        cursor.execute(f"""
            INSERT INTO {table_name} (Year, League, Section, Event_Text)
            VALUES (?, ?, ?, ?)
        """, (
            int(row["Year"]),
            row["League"],
            row["Section"],
            row["Event_Text"]
        ))

    print(f"Loaded: {file_name} -> {table_name}")
# Create the database folder
def main():
    create_database_folder()

    # Connect to database
    conn = get_connection()

    if not conn:
        return
    
    try:
        csv_files = get_csv_files()

        for file_name in csv_files:
            try:
                if file_name == "events_cleaned.csv":
                    import_events_file(conn, file_name)
                else:
                    import_stat_file(conn, file_name)

            except Exception as e:
                print(f"Error loading {file_name}: {e}")

        conn.commit()
        print("Database import completed.")

    finally:
        conn.close()

if __name__ == "__main__":
    main()