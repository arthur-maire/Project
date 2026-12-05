"""MetroCare Community Hospital - Emergency Room analysis (Streamlit app).

Run from the scripts folder:
    uv run streamlit run app.py
"""

import hashlib

import matplotlib

matplotlib.use("Agg")  # charts are drawn off-screen (no window), required on a server

import streamlit as st
from app_utils import find_data_dir, load_default_data, load_uploaded_data

st.set_page_config(
    page_title="MetroCare ER analysis",
    page_icon="🏥",
    layout="wide",
)


# ---------- Sidebar: choose the data source ----------
def load_data_from_sidebar():
    """Load the data (course files or uploaded files) and store it in session_state."""
    st.sidebar.header("Data source")
    data_dir = find_data_dir()

    options = ["Upload my own files"]
    if data_dir is not None:
        options.insert(0, "Course data (data folder)")
    source = st.sidebar.radio("Which files should be analysed?", options)

    if source == "Course data (data folder)":
        df_final, original_dfs = load_default_data(str(data_dir))
        cache_key = f"default:{data_dir}"
    else:
        csv_files = st.sidebar.file_uploader(
            "ER files (CSV, separator ';')", type="csv", accept_multiple_files=True
        )
        mapping_file = st.sidebar.file_uploader(
            "Gender mapping table (Excel)", type=["xlsx"]
        )
        if not csv_files or mapping_file is None:
            st.sidebar.info("Upload at least one CSV file and the mapping table.")
            return None

        csv_contents = [f.getvalue() for f in csv_files]
        mapping_content = mapping_file.getvalue()
        try:
            df_final, original_dfs = load_uploaded_data(
                csv_contents, [f.name for f in csv_files], mapping_content
            )
        except (ValueError, KeyError) as error:
            st.sidebar.error(f"These files could not be combined: {error}")
            return None

        digest = hashlib.md5(b"".join(csv_contents) + mapping_content).hexdigest()
        cache_key = f"upload:{digest}"

    st.sidebar.success(f"{len(df_final):,} visits loaded")
    st.session_state["df_final"] = df_final
    st.session_state["original_dfs"] = original_dfs
    st.session_state["cache_key"] = cache_key
    return df_final


df_final = load_data_from_sidebar()
if df_final is None:
    st.session_state.pop("df_final", None)

# ---------- Navigation between the 3 pages ----------
pages = [
    st.Page("views/presentation.py", title="Project overview", icon="🏥", default=True),
    st.Page("views/questions.py", title="Team questions", icon="❓"),
    st.Page("views/data_and_charts.py", title="Final table & charts", icon="📊"),
]
st.navigation(pages).run()
