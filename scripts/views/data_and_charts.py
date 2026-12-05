"""Page 3: the consolidated table (concat + merge), the charts and the exports."""

import streamlit as st
from app_utils import (
    bar_chart,
    build_exports,
    final_table_to_excel,
    visits_per_department,
    visits_per_gender,
)

st.title("📊 Final table & charts")

df_final = st.session_state.get("df_final")
if df_final is None:
    st.warning("No data loaded yet. Choose or upload files in the sidebar.")
    st.stop()
original_dfs = st.session_state["original_dfs"]

# ---------- Final table ----------
st.header("Consolidated table (concatenation + merge)")
st.caption(
    f"{df_final.shape[0]:,} lines × {df_final.shape[1]} columns. "
    "The `patient_gender_description` column comes from the mapping table."
)

with st.expander("Filter the table"):
    f1, f2 = st.columns(2)
    genders = sorted(df_final["patient_gender_description"].dropna().unique())
    departments = sorted(df_final["department_referral"].dropna().unique())
    chosen_genders = f1.multiselect("Gender", genders, default=genders)
    chosen_departments = f2.multiselect(
        "Department (empty = all, including no referral)", departments
    )

filtered = df_final[df_final["patient_gender_description"].isin(chosen_genders)]
if chosen_departments:
    filtered = filtered[filtered["department_referral"].isin(chosen_departments)]

st.dataframe(filtered, hide_index=True, height=420)
st.download_button(
    "⬇️ Download the full final table (Excel)",
    data=final_table_to_excel(df_final),
    file_name="HospitalER-Final.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.divider()

# ---------- Charts ----------
st.header("Graph analysis")
left, right = st.columns(2)
with left:
    st.altair_chart(
        bar_chart(
            visits_per_gender(df_final),
            "Gender",
            "Number of visits per gender",
            horizontal=True,
        ),
        width="stretch",
    )
with right:
    st.altair_chart(
        bar_chart(
            visits_per_department(df_final),
            "Department",
            "Number of visits per department",
            horizontal=True,
        ),
        width="stretch",
    )
st.caption(
    "Hover over a bar to see the exact number of visits. Visits without a department referral are not shown."
)

with st.expander("See the numbers behind the charts"):
    t1, t2 = st.columns(2)
    t1.dataframe(visits_per_gender(df_final), hide_index=True)
    t2.dataframe(visits_per_department(df_final), hide_index=True)

st.divider()

# ---------- Exports (Objective 4) ----------
st.header("Export the analysis for the committee board")
st.write(
    "Files produced by `export_analysis()` from `Final_script.py`: one Excel workbook "
    "with one sheet per answer, and the two charts as PNG images for PowerPoint."
)
exports = build_exports(original_dfs, df_final, st.session_state["cache_key"])

mime_types = {
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".png": "image/png",
}
cols = st.columns(len(exports))
for col, (file_name, content) in zip(cols, exports.items()):
    extension = "." + file_name.rsplit(".", 1)[-1]
    with col:
        if extension == ".png":
            st.image(content, width="stretch")
        st.download_button(
            f"⬇️ {file_name}",
            data=content,
            file_name=file_name,
            mime=mime_types[extension],
            key=f"download_{file_name}",
        )
