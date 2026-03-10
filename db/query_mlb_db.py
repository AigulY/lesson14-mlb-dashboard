import sqlite3
# database path
DB_PATH = "database/mlb_history.db"
# connect to the database
def get_connection():
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except sqlite3.Error as e:
        print(f"Error connecting to database: {e}")
        return None

# list of query options
def show_menu():
    print("\nChoose a query:")
    print("1. Top stolen base leaders by year")
    print("2. Players with RBI above a threshold")
    print("3. Events for a selected year and section")
    print("4. Home run leaders and events for the same year")
    print("5. Exit")

# 1. Get top stolen base leaders for a given year (name, team, stolen bases, for the chosen year, sorted)
def query_stolen_bases_by_year(conn):
    try:
        year = input("Enter year (example: 2024): ").strip()

        cursor = conn.execute("""
            SELECT Player, Team, stolen_bases
            FROM stolen_bases
            WHERE Year = ?
            ORDER BY stolen_bases DESC
            LIMIT 10
        """, (year,))

        results = cursor.fetchall()

        if results:
            print(f"\nTop stolen base leaders in {year}:")
            for row in results:
                print(f"{row[0]} | {row[1]} | SB: {row[2]}")
        else:
            print("No data found.")

    except Exception as e:
        print(f"Error: {e}")

# 2. Show players with RBI above a user-defined threshold (flexible threshold input, sorted by RBI)
def query_rbi_threshold(conn):
    try:
        threshold = float(input("Enter RBI threshold (example: 100): ").strip())

        cursor = conn.execute("""
            SELECT Player, Team, Year, rbi
            FROM rbi
            WHERE rbi > ?
            ORDER BY rbi DESC
        """, (threshold,))

        results = cursor.fetchall()

        if results:
            print(f"\nPlayers with more than {threshold} RBI:")
            for row in results:
                print(f"{row[0]} | {row[1]} | {row[2]} | RBI: {row[3]}")
        else:
            print("No players found.")

    except Exception as e:
        print(f"Error: {e}")

# 3. Show events for a selected year and section (user selects year and section, returns matching events)
def query_events_by_year_and_section(conn):
    try:
        year = input("Enter year (example: 2021): ").strip()

        print("\nChoose a section:")
        print("1. Off the field...")
        print("2. In the American League...")
        print("3. In the National League...")
        print("4. Around the League...")

        section_choice = input("Enter section option: ").strip()

        section_map = {
            "1": "Off the field...",
            "2": "In the American League...",
            "3": "In the National League...",
            "4": "Around the League..."
        }

        if section_choice not in section_map:
            print("Invalid section choice.")
            return

        section = section_map[section_choice]

        cursor = conn.execute("""
            SELECT League, Event_Text
            FROM events
            WHERE Year = ? AND Section = ?
            ORDER BY League
        """, (year, section))

        results = cursor.fetchall()

        if results:
            print(f"\nEvents for {year} | {section}")
            for row in results:
                print(f"\nLeague: {row[0]}")
                print(f"Event: {row[1]}")
        else:
            print("No events found.")

    except Exception as e:
        print(f"Error: {e}")

# 4. Join home run leaders with events from the same year (shows home run leaders and their related events for the chosen year)
def query_home_runs_and_events(conn):
    try:
        year = input("Enter year (example: 2022): ").strip()

        cursor = conn.execute("""
            SELECT h.Player, h.Team, h.home_runs, e.Section, e.Event_Text
            FROM home_runs h
            JOIN events e ON h.Year = e.Year
            WHERE h.Year = ? AND e.Section = 'Around the League...'
            ORDER BY h.home_runs DESC
            LIMIT 10
        """, (year,))

        results = cursor.fetchall()

        if results:
            print(f"\nHome run leaders and events for {year}:")
            for row in results:
                print(f"\nPlayer: {row[0]}")
                print(f"Team: {row[1]}")
                print(f"Home Runs: {row[2]}")
                print(f"Section: {row[3]}")
                print(f"Event: {row[4]}")
        else:
            print("No joined data found.")

    except Exception as e:
        print(f"Error: {e}")

def main():
    conn = get_connection()

    if not conn:
        return

    while True:
        show_menu()
        choice = input("Enter option: ").strip()
        # calls the correct query based on the user’s choice
        if choice == "1":
            query_stolen_bases_by_year(conn)
        elif choice == "2":
            query_rbi_threshold(conn)
        elif choice == "3":
            query_events_by_year_and_section(conn)
        elif choice == "4":
            query_home_runs_and_events(conn)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")

    conn.close()

if __name__ == "__main__":
    main()