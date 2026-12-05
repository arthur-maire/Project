"""Page 1: what was done in the project."""

import streamlit as st

st.title("🏥 MetroCare Community Hospital")
st.subheader(
    "Emergency Room data: from manual Excel work to an automated Python pipeline"
)

st.markdown(
    """
MetroCare Community Hospital's emergency room is the first point of contact for
a diverse population of patients. The Emergency Manager oversees patient flow,
staffing and resources, with one goal: **timely, appropriate care, high
satisfaction and controlled operational costs**.

Until now, the team consolidated and analysed the ER data **by hand in Excel**,
a slow workflow that led to many manual errors. This project automates it in Python.
"""
)

df_final = st.session_state.get("df_final")
if df_final is not None:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Source files", len(st.session_state["original_dfs"]))
    c2.metric("Visits", f"{len(df_final):,}")
    c3.metric("Columns in the final table", df_final.shape[1])
    c4.metric("Departments", df_final["department_referral"].nunique())

st.divider()
st.header("What was done")

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
#### Objective 1 · Automate the consolidation
- **Load** the two ER extracts (`HospitalER-Part1.csv`, `HospitalER-Part2.csv`, separator `;`).
- **Check** that they share the same columns, then **concatenate** them into one table.
- **Merge** the gender mapping table (`Mapping_Table_Hospital.xlsx`) on `patient_gender`
  to add a readable `patient_gender_description` column (Male / Female / Not Communicated),
  placed in 4th position.
- **Export** the final table to Excel so any team member can use it.

#### Objective 2 · Answer the teams' questions
- **Data team:** table sizes, column names, first and last 5 lines, statistical description.
- **Operational team:** number of visits, visits per gender, top 3 departments,
  average satisfaction and average waiting time.
"""
    )
with col2:
    st.markdown(
        """
#### Objective 3 · Graph analysis
- Number of visits per gender.
- Number of visits per department.

#### Objective 4 · Export the analysis
- One Excel workbook with one sheet per answer.
- The two charts as PNG images, ready for the committee board PowerPoint.

#### From notebook to reusable code
The first exploratory notebook (`Base_Project.py`) was refactored into
**functions** (`Final_script.py`), called by a short script (`Reduced_script.py`).
This web app reuses those same functions: nothing is recalculated by hand.
"""
    )

st.divider()
st.header("The pipeline")
st.graphviz_chart(
    """
digraph {
    rankdir=LR;
    node [shape=box, style="rounded,filled", fillcolor="#eef3fc", color="#2a6fdb", fontname="Helvetica"];
    p1 [label="HospitalER-Part1.csv"];
    p2 [label="HospitalER-Part2.csv"];
    map [label="Mapping_Table_Hospital.xlsx"];
    concat [label="Concatenate\\n(same columns checked)"];
    merge [label="Merge on patient_gender\\n+ gender description"];
    final [label="Final table\\nHospitalER-Final.xlsx", fillcolor="#2a6fdb", fontcolor="white"];
    qa [label="Answers to the\\nData & Business teams"];
    viz [label="Charts + Excel / PNG\\nexports"];
    p1 -> concat; p2 -> concat; concat -> merge; map -> merge; merge -> final;
    final -> qa; final -> viz;
}
"""
)

st.info(
    "Use the menu on the left to see the **answers to the teams' questions** "
    "and the **final table with the charts**. You can also upload newer ER files "
    "in the sidebar: every page updates automatically."
)
