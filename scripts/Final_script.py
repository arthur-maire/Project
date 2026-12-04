"""Functions to prepare and analyse the Hospital ER data."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


# ---------- 1. Loading ----------
def load_csv_files(paths):
    """Read several CSV files and return them in a list."""
    dataframes = []  # empty basket
    for path in paths:  # for each file...
        df = pd.read_csv(path, sep=";")  # ...read it
        dataframes.append(df)  # ...and add it to the basket
    return dataframes


# ---------- 2. Preparation ----------
def concatenate_dataframes(dataframes):
    """Stack DataFrames on top of each other after checking their columns."""
    if len(dataframes) == 0:
        raise ValueError("The list of DataFrames is empty.")

    reference_columns = set(dataframes[0].columns)  # column names of the first table
    for df in dataframes[1:]:  # compare every other table to it
        if set(df.columns) != reference_columns:
            raise ValueError("The DataFrames do not have the same column names.")

    return pd.concat(dataframes, ignore_index=True)


def add_gender_description(df, mapping):
    """Add the Male/Female column and place it in 4th position."""
    result = df.merge(
        mapping, on="patient_gender", how="left"
    )  # join on the gender code
    description = result.pop("patient_gender_description")  # take the column out...
    result.insert(
        3, "patient_gender_description", description
    )  # ...and put it back at index 3
    return result


def clean_data(er_paths, mapping_path, output_path):
    """Load, combine and enrich the data, save it to Excel, and return all tables."""
    er_dataframes = load_csv_files(er_paths)
    df_mapping = pd.read_excel(mapping_path)

    df_er = concatenate_dataframes(er_dataframes)
    df_final = add_gender_description(df_er, df_mapping)
    df_final.to_excel(output_path, index=False)

    # Keep the original tables with a readable name, for the technical questions
    original_dfs = {}
    for number, df in enumerate(er_dataframes, start=1):
        original_dfs[f"ER part {number}"] = df
    original_dfs["mapping"] = df_mapping

    return df_final, original_dfs


# ---------- 3. Helpers ----------
def to_question_table(answers):
    """Turn a {question: answer} dictionary into a Question / Answer table."""
    return pd.DataFrame(list(answers.items()), columns=["Question", "Answer"])


def plot_visits(df, column, title, xlabel, color="steelblue", save_path=None):
    """Bar chart of the number of visits per value of a column.

    If save_path is given, the chart is saved as an image instead of being shown.
    """
    fig, ax = plt.subplots()  # a new, empty chart
    counts = df[column].value_counts()
    counts.plot(
        kind="bar",
        title=title,
        xlabel=xlabel,
        ylabel="Number of visits",
        color=color,
        ax=ax,
    )
    fig.tight_layout()

    if save_path is not None:
        fig.savefig(save_path, dpi=150)  # save as PNG
        plt.close(fig)  # free the memory, nothing is displayed
    else:
        plt.show()


# ---------- 4. The three parts of the project ----------
def display_final_board(df_final):
    """Part 1: return the final table so the notebook displays it."""
    return df_final


def technical_questions(original_dfs, df_final):
    """Part 2: answer the questions from the technical team."""
    shapes = {}
    for name, df in original_dfs.items():  # size of each original table
        shapes[name] = df.shape
    shapes["final"] = df_final.shape  # size of the final table

    answers = {
        "What is the number of lines and columns in our original datasets and in our final dataset": shapes,
        "What are the column names in the final dataset": df_final.columns.tolist(),
        "What are the top 5 lines of our dataset": df_final.head(5),
        "What are the last 5 lines of our dataset": df_final.tail(5),
        "Make a general statistical description of all the dataset": df_final.describe(
            include="all"
        ),
    }
    return to_question_table(answers)


def business_questions(df_final, show_charts=True):
    """Part 3: answer the questions from the business team, with charts."""
    answers = {
        # One row = one visit (a patient can come several times)
        "How many visits were there at the hospital": len(df_final),
        "How many visits per gender (M / F) do we have at the hospital": df_final[
            "patient_gender_description"
        ].value_counts(),
        "What are the top 3 departments with the most number of visits": df_final[
            "department_referral"
        ]
        .value_counts()
        .head(3),
        "What is the average satisfaction of the patient (out of 20)": round(
            df_final["patient_sat_score_on_20"].mean(), 2
        ),
        "What is the average waiting time of the patient (minutes)": round(
            df_final["patient_waittime"].mean(), 2
        ),
    }

    if show_charts:
        plot_visits(
            df_final,
            "patient_gender_description",
            "Number of visits per gender",
            "Gender",
        )
        plot_visits(
            df_final,
            "department_referral",
            "Number of visits per department",
            "Department",
            color="blue",
        )

    return to_question_table(answers)


# ---------- 5. Export (Objective 4) ----------
def export_analysis(original_dfs, df_final, output_dir):
    """Export the analysis tables to one Excel file and the charts to PNG files.

    Returns the list of the files that were created.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)  # create the folder if needed

    # --- Technical answers: one table per question ---
    shapes = {}
    for name, df in original_dfs.items():
        shapes[name] = df.shape
    shapes["final"] = df_final.shape
    shapes_table = pd.DataFrame(
        shapes, index=["Lines", "Columns"]
    ).T  # one row per dataset
    shapes_table.index.name = "Dataset"

    columns_table = pd.DataFrame({"Column name": df_final.columns})

    # --- Business answers ---
    summary_table = pd.DataFrame(
        {
            "Question": [
                "How many visits were there at the hospital",
                "What is the average satisfaction of the patient (out of 20)",
                "What is the average waiting time of the patient (minutes)",
            ],
            "Answer": [
                len(df_final),
                round(df_final["patient_sat_score_on_20"].mean(), 2),
                round(df_final["patient_waittime"].mean(), 2),
            ],
        }
    )
    gender_table = df_final["patient_gender_description"].value_counts().reset_index()
    top3_table = df_final["department_referral"].value_counts().head(3).reset_index()

    # --- One Excel file, one sheet per table ---
    excel_path = output_dir / "HospitalER-Analysis.xlsx"
    with pd.ExcelWriter(excel_path) as writer:
        shapes_table.to_excel(writer, sheet_name="Shapes")
        columns_table.to_excel(writer, sheet_name="Column names", index=False)
        df_final.head(5).to_excel(writer, sheet_name="Top 5 lines", index=False)
        df_final.tail(5).to_excel(writer, sheet_name="Last 5 lines", index=False)
        df_final.describe(include="all").to_excel(writer, sheet_name="Statistics")
        summary_table.to_excel(writer, sheet_name="Business summary", index=False)
        gender_table.to_excel(writer, sheet_name="Visits per gender", index=False)
        top3_table.to_excel(writer, sheet_name="Top 3 departments", index=False)

    # --- Charts as PNG ---
    gender_chart = output_dir / "visits_per_gender.png"
    department_chart = output_dir / "visits_per_department.png"
    plot_visits(
        df_final,
        "patient_gender_description",
        "Number of visits per gender",
        "Gender",
        save_path=gender_chart,
    )
    plot_visits(
        df_final,
        "department_referral",
        "Number of visits per department",
        "Department",
        color="blue",
        save_path=department_chart,
    )

    return [excel_path, gender_chart, department_chart]
