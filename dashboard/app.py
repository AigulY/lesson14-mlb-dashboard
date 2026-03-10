import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
# database path
DB_PATH = "database/mlb_history.db"

LEAGUE_COLORS = {
    "AL": "#4F9CF9",
    "NL": "#F59E0B"
}

SECTION_COLORS = {
    "Off the field...": "#60A5FA",
    "In the American League...": "#2563EB",
    "In the National League...": "#F59E0B",
    "Around the League...": "#A78BFA"
}

# Configure the page
st.set_page_config(
    page_title="MLB History Dashboard",
    page_icon="⚾",
    layout="wide"
)

# STYLING
st.markdown("""
<style>
    /* Main page title */
    .main-banner {
        background: linear-gradient(90deg, #111827, #1d4ed8);
        padding: 3.2rem 1.2rem;
        border-radius: 18px;
        font-size: 3.05rem;
        font-weight: 800;
        text-align: center;
        color: #ffffff;
        margin-bottom: 0.5rem;
        border: 1px solid #243041;
        line-height: 1.5;
    }

    /* Subtitle under main title */
    .sub-text {
        color: #d1d5db;
        margin-bottom: 0.8rem;
        font-size: 1.08rem;
        text-align: center;
        line-height: 1.5;
    }

    /* Section banners */
    .section-banner {
        background-color: #0f172a;
        padding: 0.95rem 1rem;
        border-radius: 14px;
        font-size: 1.6rem;
        font-weight: 700;
        color: #ffffff;
        margin-top: 1rem;
        margin-bottom: 1rem;
        border: 1px solid #243041;
        border-left: 5px solid #4F9CF9;
        line-height: 1.3;
    }

    /* Event cards */
    .event-box {
        background-color: #111827;
        border: 1px solid #243041;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.8rem;
    }

    .event-label {
        color: #9ca3af;
        font-size: 0.9rem;
        line-height: 1.4;
    }

    .event-text {
        color: #ffffff;
        font-size: 0.98rem;
        line-height: 1.55;
        margin-top: 0.5rem;
    }

    /* Sidebar custom headings */
    .sidebar-section-title {
        font-size: 1.35rem;
        font-weight: 700;
        color: #ffffff;
        margin-top: 0.2rem;
        margin-bottom: 0.9rem;
        line-height: 1.3;
    }

    .sidebar-filter-title {
        font-size: 1rem;
        font-weight: 600;
        color: #d1d5db;
        margin-top: 0.7rem;
        margin-bottom: 0.55rem;
        line-height: 1.3;
    }

    /* Soft divider */
    .soft-divider {
        border-top: 1px solid rgba(148, 163, 184, 0.18);
        margin-top: 1.2rem;
        margin-bottom: 1.2rem;
    }

    /* Markdown titles like ### */
    h3 {
        font-size: 1.28rem !important;
        font-weight: 700 !important;
        line-height: 1.35 !important;
        margin-top: 0.35rem !important;
        margin-bottom: 0.25rem !important;
        color: #ffffff !important;
    }

    /* General paragraph text in markdown */
    div[data-testid="stMarkdownContainer"] p {
        font-size: 0.98rem;
        line-height: 1.5;
        color: #d1d5db;
    }

    /* Sidebar radio option spacing */
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        padding-top: 0.42rem !important;
        padding-bottom: 0.42rem !important;
        margin-bottom: 0.55rem !important;
    }

    /* Sidebar radio option text */
    section[data-testid="stSidebar"] div[role="radiogroup"] label p {
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        line-height: 1.45 !important;
        color: #ffffff !important;
    }

    /* Sidebar widget labels */
    section[data-testid="stSidebar"] .stSelectbox label p,
    section[data-testid="stSidebar"] .stSlider label p,
    section[data-testid="stSidebar"] .stRadio label p {
        font-size: 0.97rem !important;
        font-weight: 500 !important;
        line-height: 1.4 !important;
        color: #d1d5db !important;
    }

    /* Main page widget labels */
    .stSelectbox label p,
    .stSlider label p,
    .stRadio label p {
        font-size: 0.98rem !important;
        font-weight: 500 !important;
        line-height: 1.4 !important;
        color: #d1d5db !important;
    }

    /* Dataframe text */
    div[data-testid="stDataFrame"] {
        font-size: 0.94rem;
    }

    /* Sidebar top padding */
    section[data-testid="stSidebar"] {
        padding-top: 0.5rem;
    }
            
        /* Standard app accent color for interactive controls */
    :root {
        --app-accent: #4F9CF9;
        --app-accent-soft: rgba(79, 156, 249, 0.18);
    }

    /* Slider */
    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background-color: var(--app-accent) !important;
        border-color: var(--app-accent) !important;
    }

    .stSlider [data-baseweb="slider"] > div > div > div {
        background-color: var(--app-accent) !important;
    }

    /* Selectbox / text input / number input focus */
    .stSelectbox div[data-baseweb="select"] > div:focus-within,
    .stTextInput input:focus,
    .stNumberInput input:focus,
    .stTextArea textarea:focus {
        border-color: var(--app-accent) !important;
        box-shadow: 0 0 0 1px var(--app-accent) !important;
    }

    /* Radio selected text area */
    .stRadio [role="radiogroup"] label[data-checked="true"] {
        background-color: var(--app-accent-soft) !important;
        border-radius: 8px;
    }

    /* Checkbox accent */
    .stCheckbox input:checked {
        accent-color: var(--app-accent);
    }

    /* General input accent where supported */
    input, select, textarea {
        accent-color: var(--app-accent);
    }
</style>
""", unsafe_allow_html=True)

# FUNCTIONS
# Connect to the database and get all stat tables names except events (events is handled separately)
@st.cache_data
def get_table_names():
    with sqlite3.connect(DB_PATH) as conn:
        query = """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
              AND name != 'events'
        """
        tables = pd.read_sql_query(query, conn)

    return tables["name"].tolist()

# Load one stat table from the database
@st.cache_data
def load_stat_data(table_name):
    with sqlite3.connect(DB_PATH) as conn:
        query = f"SELECT * FROM {table_name}"
        df = pd.read_sql_query(query, conn)

    return df

# Load the events table from the database
@st.cache_data
def load_events_data():
    with sqlite3.connect(DB_PATH) as conn:
        query = "SELECT * FROM events"
        df = pd.read_sql_query(query, conn)

    return df
    
# The metric column is the last column after id, Year, League, Player, Team
def get_metric_column(df):
    return df.columns[-1]

# Change underscores to spaces and title-case the metric name
def format_metric_name(metric_name):
    return metric_name.replace("_", " ").title()

# soft horizontal divider
def render_soft_divider():
    st.markdown('<div class="soft-divider"></div>', unsafe_allow_html=True)

# soft vertical divider between columns
def render_vertical_divider(height="360px", margin_top="0"):
    st.markdown(
        f"""
        <div style="
            border-left: 1px solid rgba(148, 163, 184, 0.1);
            min-height: {height};
            height: 100%;
            margin-top: {margin_top};
            margin-left: auto;
            margin-right: auto;
        "></div>
        """,
        unsafe_allow_html=True
    )

# TITLE
st.markdown('<div class="main-banner">⚾ MLB History Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-text">Review baseball league leaders and historical events through dedicated statistics and event views.</div>',
    unsafe_allow_html=True
)

render_soft_divider()

# LOAD DATA
table_names = get_table_names()
events_df = load_events_data()

# Clean events data
events_df["Year"] = pd.to_numeric(events_df["Year"], errors="coerce")
events_df = events_df.dropna(subset=["Year"])
events_df["Year"] = events_df["Year"].astype(int)

# Sidebar filoters
st.sidebar.markdown('<div class="sidebar-section-title">Go to Section</div>', unsafe_allow_html=True)
page_section = st.sidebar.radio(
    "",
    ["Full Dashboard", "Statistics Explorer", "Events Explorer"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

st.sidebar.markdown('<div class="sidebar-filter-title">Statistics Filters</div>', unsafe_allow_html=True)

selected_table = st.sidebar.selectbox(
    "Choose a stat table",
    table_names,
    key="stat_table"
)

stat_df = load_stat_data(selected_table)
metric_col = get_metric_column(stat_df)
metric_label = format_metric_name(metric_col)

# Clean stat data
stat_df["Year"] = pd.to_numeric(stat_df["Year"], errors="coerce")
stat_df[metric_col] = pd.to_numeric(stat_df[metric_col], errors="coerce")
stat_df = stat_df.dropna(subset=["Year", metric_col])
stat_df["Year"] = stat_df["Year"].astype(int)

min_year = int(stat_df["Year"].min())
max_year = int(stat_df["Year"].max())

selected_stat_year = st.sidebar.slider(
    "Choose a year",
    min_year,
    max_year,
    max_year,
    key="stat_year"
)

league_options = sorted(stat_df["League"].dropna().unique().tolist())

selected_league = st.sidebar.selectbox(
    "Choose a league",
    league_options,
    key="stat_league"
)

# page selection
# STATISTICS EXPLORER SECTION
if page_section in ["Full Dashboard", "Statistics Explorer"]:
    st.markdown('<div class="section-banner">📊 Statistics Explorer</div>', unsafe_allow_html=True)

    # Filter stat data
    filtered_stat_df = stat_df[
        (stat_df["Year"] == selected_stat_year) &
        (stat_df["League"] == selected_league)
    ].copy()

    year_compare_df = stat_df[stat_df["Year"] == selected_stat_year].copy()

    if not filtered_stat_df.empty:
        selected_player = filtered_stat_df.iloc[0]["Player"]
        selected_team = filtered_stat_df.iloc[0]["Team"]
        selected_value = filtered_stat_df.iloc[0][metric_col]
    else:
        selected_player = "No data"
        selected_team = "No data"
        selected_value = "No data"

 
    render_soft_divider()
    st.markdown("### Selected Leader Table")
    st.caption("View the league leader record for the selected statistic, year, and league.")
    st.dataframe(filtered_stat_df, use_container_width=True)

    # Statistics charts row 1
    stat_chart_row1_col1, stat_chart_row1_divider, stat_chart_row1_col2 = st.columns([1, 0.03, 1])

    # This chart uses the selected year and shows one leader row for AL and one leader row for NL
    with stat_chart_row1_col1:
        st.markdown("### AL vs NL Leader Comparison")
        st.caption("Compare American League and National League leader values for the selected statistic and year.")

        if not year_compare_df.empty:
            fig_compare = px.bar(
                year_compare_df,
                x="League",
                y=metric_col,
                color="League",
                hover_data=["Player", "Team"],
                title=f"{metric_label} Leaders in {selected_stat_year}",
                color_discrete_map=LEAGUE_COLORS
            )
            fig_compare.update_layout(
                xaxis_title="League",
                yaxis_title=metric_label,
                height=320,
                title_x=0.25
            )
            st.plotly_chart(fig_compare, use_container_width=True)
        else:
            st.info("No comparison data found.")

    with stat_chart_row1_divider:
        render_vertical_divider(height="360px")

    # This chart uses all years in the selected stat table and draws one line for AL and one line for NL
    with stat_chart_row1_col2:
        st.markdown("### Leader Trend Over Time")
        st.caption("Compare how league leader values changed over time for the selected statistic.")

        if not stat_df.empty:
            fig_trend = px.line(
                stat_df,
                x="Year",
                y=metric_col,
                color="League",
                hover_data=["Player", "Team"],
                markers=True,
                title=f"{metric_label} League Leaders by Year",
                color_discrete_map=LEAGUE_COLORS
            )
            fig_trend.update_layout(
                xaxis_title="Year",
                yaxis_title=metric_label,
                height=320,
                title_x=0.25
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("No trend data found.")

    # Statistics charts row 2
    stat_chart_row2_col1, stat_chart_row2_divider, stat_chart_row2_col2 = st.columns([1, 0.03, 1])

    # This chart helps show whether the selected year's leader value is low, typical, or high compared with other years
    with stat_chart_row2_col1:
        st.markdown("### Distribution of Leader Values Across Years")
        st.caption("This histogram shows how the leader values are distributed across all years for the selected stat.")

        if not stat_df.empty:
            fig_hist = px.histogram(
                stat_df,
                x=metric_col,
                color="League",
                nbins=12,
                barmode="overlay",
                opacity=0.7,
                hover_data=["Year", "Player", "Team"],
                title=f"Distribution of {metric_label} Leader Values",
                color_discrete_map=LEAGUE_COLORS
            )
            fig_hist.update_layout(
                xaxis_title=metric_label,
                yaxis_title="Count of Years",
                height=320,
                title_x=0.25
            )
            st.plotly_chart(fig_hist, use_container_width=True)
        else:
            st.info("No histogram data found.")

    with stat_chart_row2_divider:
        render_vertical_divider(height="360px", margin_top="2.2rem")

    # This table gives the player names, teams, and values behind the selected-year comparison chart
    with stat_chart_row2_col2:
        st.markdown("### Leader Snapshot")
        st.caption("This table shows the AL and NL leader rows for the selected year.")

        if not year_compare_df.empty:
            st.dataframe(
                year_compare_df[["League", "Player", "Team", metric_col]],
                use_container_width=True,
                height=320
            )
        else:
            st.info("No leader snapshot found.")

    render_soft_divider()

# EVENTS EXPLORER SECTION
if page_section in ["Full Dashboard", "Events Explorer"]:
    st.markdown('<div class="section-banner">📰 Events Explorer</div>', unsafe_allow_html=True)

    render_soft_divider()

    event_mode = st.radio(
        "Choose event view mode",
        ["Summary View", "Detailed Year View"],
        horizontal=True
    )

    event_years = sorted(events_df["Year"].unique().tolist())
    event_min_year = int(min(event_years))
    event_max_year = int(max(event_years))

    if event_mode == "Summary View":
        summary_col1, summary_col2 = st.columns(2)

        with summary_col1:
            selected_event_range = st.slider(
                "Choose a year range for event summaries",
                event_min_year,
                event_max_year,
                (max(event_min_year, event_max_year - 10), event_max_year)
            )

        range_events_df = events_df[
            (events_df["Year"] >= selected_event_range[0]) &
            (events_df["Year"] <= selected_event_range[1])
        ].copy()

        event_chart_col1, event_chart_divider, event_chart_col2 = st.columns([1, 0.03, 1])

        with event_chart_col1:
            st.markdown("### Event Count by Year")
            st.caption("Compare the number of historical event records across the selected year range.")

            if not range_events_df.empty:
                events_by_year_df = range_events_df.groupby("Year").size().reset_index(name="Event Count")

                fig_events_year = px.bar(
                    events_by_year_df,
                    x="Year",
                    y="Event Count",
                    title=f"Event Count by Year ({selected_event_range[0]} to {selected_event_range[1]})",
                    height=320
                )
                fig_events_year.update_layout(
                    xaxis_title="Year",
                    yaxis_title="Event Count",
                    title_x=0.25
                )
                st.plotly_chart(fig_events_year, use_container_width=True)
            else:
                st.info("No event summary data found.")

        with event_chart_divider:
            render_vertical_divider(height="360px", margin_top="2.2rem")

        with event_chart_col2:
            st.markdown("### Event Count by Section")
            st.caption("Explore how historical event records are distributed across sections within the selected range.")

            if not range_events_df.empty:
                events_by_section_df = range_events_df.groupby("Section").size().reset_index(name="Event Count")

                fig_events_section = px.bar(
                    events_by_section_df,
                    x="Section",
                    y="Event Count",
                    color="Section",
                    title=f"Event Count by Section ({selected_event_range[0]} to {selected_event_range[1]})",
                    height=320,
                    color_discrete_map=SECTION_COLORS
                )
                fig_events_section.update_layout(
                    xaxis_title="Section",
                    yaxis_title="Event Count",
                    title_x=0.25
                )
                st.plotly_chart(fig_events_section, use_container_width=True)
            else:
                st.info("No section summary data found.")

    else:
        # Two main columns for detailed event view:
        # left side for year & charts
        # right side for section & event cards
        detail_left_col, detail_divider_col, detail_right_col = st.columns([1, 0.03, 1])
        
        # left side has a year selector and two charts that update based on the selected year
        with detail_left_col:
            selected_event_year = st.selectbox(
                "Choose an exact event year",
                event_years,
                index=len(event_years) - 1
            )

            year_events_df = events_df[events_df["Year"] == selected_event_year].copy()

            st.markdown("### Event Count by Section")
            st.caption("This chart shows how many event notes appear in each section for the selected year.")

            # This chart uses the selected year and groups the event rows by section
            if not year_events_df.empty:
                year_section_count_df = year_events_df.groupby("Section").size().reset_index(name="Event Count")

                fig_detail_section = px.bar(
                    year_section_count_df,
                    x="Section",
                    y="Event Count",
                    color="Section",
                    title=f"Event Count by Section in {selected_event_year}",
                    color_discrete_map=SECTION_COLORS
                )
                fig_detail_section.update_layout(
                    xaxis_title="Section",
                    yaxis_title="Event Count",
                    height=320,
                    title_x=0.25
                )
                st.plotly_chart(fig_detail_section, use_container_width=True)
            else:
                st.info("No event data found for the selected year.")

            st.markdown("### Event Count by League")
            st.caption("This chart shows how many event notes belong to each league for the selected year.")

            # This chart uses the selected year and groups the event rows by league
            if not year_events_df.empty:
                year_league_count_df = year_events_df.groupby("League").size().reset_index(name="Event Count")

                fig_detail_league = px.bar(
                    year_league_count_df,
                    x="League",
                    y="Event Count",
                    color="League",
                    title=f"Event Count by League in {selected_event_year}",
                    color_discrete_map=LEAGUE_COLORS
                )
                fig_detail_league.update_layout(
                    xaxis_title="League",
                    yaxis_title="Event Count",
                    height=320,
                    title_x=0.25
                )
                st.plotly_chart(fig_detail_league, use_container_width=True)
            else:
                st.info("No league event data found.")

        with detail_divider_col:
            render_vertical_divider(height="760px", margin_top="2.2rem")

        with detail_right_col:
            event_sections = sorted(events_df["Section"].dropna().unique().tolist())

            selected_event_section = st.selectbox(
                "Choose an event section",
                event_sections
            )

            detailed_events_df = events_df[
                (events_df["Year"] == selected_event_year) &
                (events_df["Section"] == selected_event_section)
            ].copy()

            st.markdown("### Historical Event Details")
            st.caption("These event cards show the detailed event notes for the selected year and section.")

            # These cards use the selected year and selected section to filter the event rows and show the event text along with league and section labels
            if not detailed_events_df.empty:
                for _, row in detailed_events_df.iterrows():
                    st.markdown(
                        f"""
                        <div class="event-box">
                            <div class="event-label"><strong>League:</strong> {row["League"]}</div>
                            <div class="event-label"><strong>Section:</strong> {row["Section"]}</div>
                            <div class="event-text">{row["Event_Text"]}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            else:
                st.info("No events found for the selected year and section.")