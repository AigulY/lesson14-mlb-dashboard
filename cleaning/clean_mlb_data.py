import os
import pandas as pd

INPUT_FOLDER = "data/raw"
OUTPUT_FOLDER = "data/cleaned"
# Create the cleaned folder if it does not exist
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Get all raw CSV files
csv_files = [f for f in os.listdir(INPUT_FOLDER) if f.endswith("_raw.csv")]

for file in csv_files:
    try:
        print(f"Processing file: {file}")
        # Building the full input path
        file_path = os.path.join(INPUT_FOLDER, file)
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
        cleaned_rows = cleaned_rows.drop_duplicates()

        # show the number of rows after cleaning
        print(f"Rows after cleaning: {len(cleaned_rows)}")

        # building the cleaned file name
        cleaned_filename = file.replace("_raw.csv", "_cleaned.csv")
        output_path = os.path.join(OUTPUT_FOLDER, cleaned_filename)

        cleaned_rows.to_csv(output_path, index=False)

        print(f"Saved: {output_path}")

    except Exception as e:
        print(f"Error processing {file}: {e}")