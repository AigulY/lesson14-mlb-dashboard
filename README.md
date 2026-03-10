# MLB History Dashboard Project

This project was built for the final Python course assignment. It brings together all main lesson requirements in one repository: web scraping, data cleaning, database import, SQL queries with joins, and an interactive dashboard.

The project uses historical Major League Baseball data from Baseball Almanac. It collects league leader statistics and baseball event notes, saves them into CSV files, imports them into SQLite, and presents the results in a Streamlit dashboard.

## Project Summary

This project includes all four required parts from the assignment:

1. **Web Scraping Program**  
   Uses Selenium to collect baseball history data from the website and saves raw CSV files.

2. **Data Cleaning Program**  
   Uses Pandas to clean raw files, remove invalid or duplicate rows, and save cleaned CSV files.

3. **Database Import and Query Programs**  
   Imports each cleaned CSV file into SQLite as a separate table and allows command-line queries, including joins.

4. **Dashboard Program**  
   Uses Streamlit and Plotly to display the data in an interactive dashboard with filters, charts, and event details.

## Live App

[MLB History Dashboard](https://mlb-capstone-project.onrender.com/)

## Assignment Requirements Covered

This project closes all main lesson requirements:

### Web Scraping
- Uses Selenium to retrieve data from the web
- Extracts year, statistics, and event details
- Saves raw data as CSV files
- Handles missing or invalid rows during processing
- Uses browser-based scraping with Chrome WebDriver
- Avoids redundant requests by scraping selected pages only

### Data Cleaning and Transformation
- Loads raw CSV files into Pandas DataFrames
- Cleans missing, invalid, and duplicate rows
- Applies numeric conversion and text cleanup
- Saves cleaned CSV files into a separate folder
- Prints before and after row counts during cleaning

### Database Import
- Imports cleaned CSV files into a SQLite database
- Creates separate tables for each dataset
- Uses proper numeric and text data types
- Includes error handling during import

### Database Query Program
- Supports command-line interaction through a menu
- Includes flexible filtering by year, section, and statistic
- Includes SQL joins between stats and events tables
- Displays results clearly in the terminal

### Dashboard / App Functionality
- Built with Streamlit
- Includes more than three visualizations
- Uses filters such as dropdowns, radio buttons, and sliders
- Updates visuals dynamically based on user input
- Includes clear chart titles and descriptions
- Allows the user to explore both statistics and event data

### Code Quality and Documentation
- Code is organized by folders
- Comments explain major steps in the code
- README includes summary and a screenshot

## Data Source

This project uses baseball history data from Baseball Almanac.

- Main website: [Baseball Almanac](https://www.baseball-almanac.com/)
- Year-by-year history pages and league leader data were used as the main source

## Folder Structure

```text
lesson14_mlb_dashboard/
│
├── scraping/
│   └── scrape_mlb_history.py
│
├── cleaning/
│   └── clean_mlb_data.py
│
├── db/
│   ├── import_csv_to_sqlite.py
│   └── query_mlb_db.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── raw/
│   └── cleaned/
│
├── database/
│   └── mlb_history.db
│
├── screenshots/
│   ├── mlb_dashboard_screenshot_1.png
│   ├── mlb_dashboard_screenshot_2.png
│   ├── mlb_dashboard_screenshot_3.png
│   └── mlb_dashboard_screenshot_4.png
│
├── requirements.txt
└── README.md

