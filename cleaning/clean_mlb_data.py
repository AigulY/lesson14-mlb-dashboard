import os
import pandas as pd

INPUT_FOLDER = "data/raw"
OUTPUT_FOLDER = "data/cleaned"
# Create the cleaned folder if it does not exist
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Get all raw CSV files
csv_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith("_raw.csv")]


def clean_stat_file(file_name):
    print(f"Processing stat file: {file_name}")
    # Building the full input path
    file_path = os.path.join(INPUT_FOLDER, file_name)
    # Read the CSV file into a DataFrame
    df = pd.read_csv(file_path)
    # Show number of rows before cleaning
    print(f"Rows before cleaning: {len(df)}")
    # The last column is the metric column
    metric_col = df.columns[-1]
    # checking that Year is presented and not equal to the header text
    valid_year = df["Year"].notna() & (df["Year"].astype(str).str.lower() != "year")
    # Keep only AL and NL rows
    valid_league = df["League"].isin(["AL", "NL"])
    # Convert the metric column to numeric
    df[metric_col] = pd.to_numeric(df[metric_col], errors="coerce")
    valid_metric = df[metric_col].notna()

    # Keep rows that pass all checks
    is_valid = valid_year & valid_league & valid_metric
    cleaned_rows = df[is_valid].copy()

    # Clean text columns
    cleaned_rows["Year"] = cleaned_rows["Year"].astype(int)
    cleaned_rows["League"] = cleaned_rows["League"].astype(str).str.strip()
    cleaned_rows["Player"] = cleaned_rows["Player"].astype(str).str.strip()
    cleaned_rows["Team"] = cleaned_rows["Team"].astype(str).str.strip()
    cleaned_rows[metric_col] = cleaned_rows[metric_col].astype(float)

    # Remove duplicate rows
    cleaned_rows = cleaned_rows.drop_duplicates(subset=["Year", "League", "Player", "Team", metric_col])

    # to count how many rows were removed during cleaning
    removed_rows = len(df) - len(cleaned_rows)

    # Show the number of rows after cleaning
    print(f"Rows after cleaning: {len(cleaned_rows)}")
    print(f"Rows removed during cleaning: {removed_rows}")

    # Build the cleaned file name
    cleaned_filename = file_name.replace("_raw.csv", "_cleaned.csv")
    output_path = os.path.join(OUTPUT_FOLDER, cleaned_filename)

    # Save cleaned file
    cleaned_rows.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")


def clean_events_file(file_name):
    print(f"Processing events file: {file_name}")
    # Build the full input path
    file_path = os.path.join(INPUT_FOLDER, file_name)
    df = pd.read_csv(file_path)
    
    # Show the number of rows before cleaning
    print(f"Rows before cleaning: {len(df)}")
    # Check required columns
    required_columns = ["Year", "League", "Section", "Event_Text"]
    missing_columns = [col for col in required_columns if col not in df.columns]

    if missing_columns:
        print(f"Missing columns in {file_name}: {missing_columns}")
        return
    # Validate Year and League
    valid_year = df["Year"].notna() & (df["Year"].astype(str).str.lower() != "year")
    valid_league = df["League"].isin(["AL", "NL"])
    # Validate text fields
    valid_section = df["Section"].notna() & (df["Section"].astype(str).str.strip() != "")
    valid_event = df["Event_Text"].notna() & (df["Event_Text"].astype(str).str.strip() != "")
    # Keep rows that pass all checks
    is_valid = valid_year & valid_league & valid_section & valid_event
    cleaned_rows = df[is_valid].copy()
    
    # Clean columns
    cleaned_rows["Year"] = cleaned_rows["Year"].astype(int)
    cleaned_rows["League"] = cleaned_rows["League"].astype(str).str.strip()
    cleaned_rows["Section"] = cleaned_rows["Section"].astype(str).str.strip()
    cleaned_rows["Event_Text"] = cleaned_rows["Event_Text"].astype(str).str.strip()
    
    # Removing duplicated rows
    cleaned_rows = cleaned_rows.drop_duplicates(subset=["Year", "Section", "Event_Text"])

    # to count how many rows were removed during cleaning
    removed_rows = len(df) - len(cleaned_rows)

    # show the number of rows after cleaning
    print(f"Rows after cleaning: {len(cleaned_rows)}")
    print(f"Rows removed during cleaning: {removed_rows}")

    # building the cleaned file name
    cleaned_filename = file_name.replace("_raw.csv", "_cleaned.csv")
    output_path = os.path.join(OUTPUT_FOLDER, cleaned_filename)

    cleaned_rows.to_csv(output_path, index=False)

    print(f"Saved: {output_path}")


for file_name in csv_files:
    try:
        if file_name == "events_raw.csv":
            clean_events_file(file_name)
        else:
            clean_stat_file(file_name)

    except Exception as e:
        print(f"Error processing {file_name}: {e}")