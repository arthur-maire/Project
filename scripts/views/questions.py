"""Page 2: answers to the questions of the Data team and of the Operational team."""

import streamlit as st
from app_utils import (
    business_kpis,
    shapes_table,
    visits_per_department,
    visits_per_gender,
)

st.title("❓ Answers to the teams' questions")

df_final = st.session_state.get("df_final")
if df_final is None:
    st.warning("No data loaded yet. Choose or upload files in the sidebar.")
    st.stop()
original_dfs = st.session_state["original_dfs"]

tab_data, tab_business = st.tabs(
    ["🧑‍💻 Data team (technical)", "🏥 Operational team (business)"]
)

# ---------- Technical questions ----------
with tab_data:
    st.subheader(
        "1. Number of lines and columns in the original datasets and in the final dataset"
    )
    st.dataframe(shapes_table(original_dfs, df_final), hide_index=True, width="content")
    er_lines = sum(
        df.shape[0] for name, df in original_dfs.items() if name != "Mapping table"
    )
    if er_lines == len(df_final):
        st.caption(
            f"✅ The ER files add up to {er_lines:,} lines, exactly the final table: "
            "no line was lost or duplicated by the merge. The final table has one more "
            "column (the gender description)."
        )

    st.subheader("2. Column names in the final dataset")
    st.write(", ".join(f"`{col}`" for col in df_final.columns))

    st.subheader("3. Top 5 lines of the dataset")
    st.dataframe(df_final.head(5), hide_index=True)

    st.subheader("4. Last 5 lines of the dataset")
    st.dataframe(df_final.tail(5), hide_index=True)

    st.subheader("5. General statistical description of the whole dataset")
    numeric_only = st.toggle("Numeric columns only", value=False)
    if numeric_only:
        description = df_final.describe()
    else:
        description = df_final.describe(include="all")
    st.dataframe(description.astype(str))

# ---------- Business questions ----------
with tab_business:
    kpis = business_kpis(df_final)

    st.subheader("1. How many visits were there at the hospital?")
    st.metric("Total visits", f"{kpis['visits']:,}")
    st.caption("One line of the table = one visit (a patient can come several times).")

    st.subheader("2. How many visits per gender (M / F)?")
    gender = visits_per_gender(df_final)
    cols = st.columns(len(gender))
    for col, (_, row) in zip(cols, gender.iterrows()):
        share = row["Number of visits"] / kpis["visits"]
        col.metric(row["Gender"], f"{row['Number of visits']:,}")
        col.caption(f"{share:.1%} of visits")

    st.subheader("3. Top 3 departments with the most visits")
    top3 = visits_per_department(df_final).head(3)
    top3.insert(0, "Rank", range(1, len(top3) + 1))
    st.dataframe(top3, hide_index=True, width="content")
    no_referral = df_final["department_referral"].isna().sum()
    st.caption(
        f"{no_referral:,} visits ({no_referral / kpis['visits']:.0%}) have no department "
        "referral: they are not counted in this ranking."
    )

    st.subheader("4. Average satisfaction of the patient")
    st.metric("Average satisfaction", f"{kpis['avg_satisfaction']} / 20")
    st.caption(
        f"Calculated on the {kpis['satisfaction_answers']:,} visits where the patient "
        f"gave a score ({kpis['satisfaction_answers'] / kpis['visits']:.0%} of visits)."
    )

    st.subheader("5. Average waiting time of the patient")
    st.metric("Average waiting time", f"{kpis['avg_waiting_time']} min")
