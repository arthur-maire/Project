"""Helper functions for the Streamlit app: data loading, answers, charts and exports.

The data processing itself is NOT rewritten here: it reuses the functions of
Final_script.py (load / concatenate / merge / export).
"""

import io
import tempfile
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st
from Final_script import (
    add_gender_description,
    concatenate_dataframes,
    export_analysis,
    load_csv_files,
)

# ---------- Paths ----------
SCRIPTS_DIR = Path(__file__).resolve().parent
# The project keeps its data in ../data (same as Reduced_script.py).
# We also accept a "data" folder next to the app, handy for an online deployment.
CANDIDATE_DATA_DIRS = [SCRIPTS_DIR.parent / "data", SCRIPTS_DIR / "data"]

ER_FILE_NAMES = ["HospitalER-Part1.csv", "HospitalER-Part2.csv"]
MAPPING_FILE_NAME = "Mapping_Table_Hospital.xlsx"

BAR_COLOR = "#2a6fdb"  # one series per chart, so one single colour


def find_data_dir():
    """Return the first folder that contains all the course files, or None."""
    for folder in CANDIDATE_DATA_DIRS:
        files = [folder / name for name in ER_FILE_NAMES + [MAPPING_FILE_NAME]]
        if all(f.exists() for f in files):
            return folder
    return None


# ---------- Loading (cached, so it only runs once per set of files) ----------
def _build_tables(csv_sources, mapping_source, csv_names):
    """Run the Final_script pipeline and return (df_final, original_dfs)."""
    er_dataframes = load_csv_files(csv_sources)
    df_mapping = pd.read_excel(mapping_source)

    df_er = concatenate_dataframes(er_dataframes)  # raises ValueError if columns differ
    df_final = add_gender_description(df_er, df_mapping)

    original_dfs = {}
    for name, df in zip(csv_names, er_dataframes):
        original_dfs[name] = df
    original_dfs["Mapping table"] = df_mapping
    return df_final, original_dfs


@st.cache_data(show_spinner="Loading the course data...")
def load_default_data(data_dir):
    """Load the 3 course files from the data folder."""
    data_dir = Path(data_dir)
    csv_paths = [data_dir / name for name in ER_FILE_NAMES]
    names = [f"ER part {i}" for i in range(1, len(csv_paths) + 1)]
    return _build_tables(csv_paths, data_dir / MAPPING_FILE_NAME, names)


@st.cache_data(show_spinner="Processing your files...")
def load_uploaded_data(csv_contents, csv_names, mapping_content):
    """Load files uploaded on the web page (given as raw bytes so they can be cached)."""
    csv_sources = [io.BytesIO(content) for content in csv_contents]
    return _build_tables(csv_sources, io.BytesIO(mapping_content), csv_names)


# ---------- Answers to the two teams ----------
def shapes_table(original_dfs, df_final):
    """Number of lines and columns of every original table and of the final one."""
    rows = []
    for name, df in original_dfs.items():
        rows.append({"Dataset": name, "Lines": df.shape[0], "Columns": df.shape[1]})
    rows.append(
        {
            "Dataset": "Final dataset",
            "Lines": df_final.shape[0],
            "Columns": df_final.shape[1],
        }
    )
    return pd.DataFrame(rows)


def visits_per_gender(df_final):
    counts = df_final["patient_gender_description"].value_counts()
    return counts.rename_axis("Gender").reset_index(name="Number of visits")


def visits_per_department(df_final):
    counts = df_final[
        "department_referral"
    ].value_counts()  # visits without referral are excluded
    return counts.rename_axis("Department").reset_index(name="Number of visits")


def business_kpis(df_final):
    """The three single-number answers of the business team."""
    return {
        "visits": len(df_final),  # one row = one visit
        "avg_satisfaction": round(df_final["patient_sat_score_on_20"].mean(), 2),
        "satisfaction_answers": int(df_final["patient_sat_score_on_20"].notna().sum()),
        "avg_waiting_time": round(df_final["patient_waittime"].mean(), 2),
    }


# ---------- Charts ----------
def bar_chart(table, category, title, horizontal=False):
    """Interactive bar chart (with tooltip) of a 'Number of visits' table."""
    value = "Number of visits"
    if horizontal:
        x = alt.X(f"{value}:Q", title=value)
        y = alt.Y(f"{category}:N", sort="-x", title=None)
    else:
        x = alt.X(
            f"{category}:N", sort="-y", title=category, axis=alt.Axis(labelAngle=0)
        )
        y = alt.Y(f"{value}:Q", title=value)

    bars = (
        alt.Chart(table, title=title)
        .mark_bar(
            color=BAR_COLOR,
            cornerRadiusEnd=4,
        )
        .encode(
            x=x,
            y=y,
            tooltip=[
                alt.Tooltip(f"{category}:N"),
                alt.Tooltip(f"{value}:Q", format=","),
            ],
        )
    )
    return bars.configure_axis(grid=False).configure_view(strokeWidth=0)


# ---------- Exports (Objective 4) ----------
@st.cache_data(show_spinner="Preparing the export files...")
def build_exports(_original_dfs, _df_final, cache_key):
    """Run Final_script.export_analysis in a temporary folder and return the file bytes.

    The leading underscore tells Streamlit not to hash the DataFrames;
    cache_key identifies the data set instead.
    """
    with tempfile.TemporaryDirectory() as tmp:
        paths = export_analysis(_original_dfs, _df_final, tmp)
        return {Path(p).name: Path(p).read_bytes() for p in paths}


def final_table_to_excel(df_final):
    """The consolidated table as an Excel file (Objective 1, step 2)."""
    buffer = io.BytesIO()
    df_final.to_excel(buffer, index=False)
    return buffer.getvalue()
