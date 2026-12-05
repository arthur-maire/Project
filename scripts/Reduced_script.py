# %%
from Final_script import (
    business_questions,
    clean_data,
    display_final_board,
    export_analysis,
    technical_questions,
)

df_final, original_dfs = clean_data(
    er_paths=["../data/HospitalER-Part1.csv", "../data/HospitalER-Part2.csv"],
    mapping_path="../data/Mapping_Table_Hospital.xlsx",
    output_path="../data/HospitalER-Final.xlsx",
)

# %%
# Display the final board
display_final_board(df_final)

# %%
# Questions from technical team
technical_questions(original_dfs, df_final)

# %%
# Questions from business team
business_questions(df_final)

# %%
# Export the analysis tables (Excel) and the charts (PNG)
export_analysis(original_dfs, df_final, output_dir="../outputs")

# %%
