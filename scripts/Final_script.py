"""Functions to prepare and analyse the Hospital ER data."""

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


def plot_visits(df, column, title, xlabel, color="steelblue"):
    """Bar chart of the number of visits per value of a column."""
    counts = df[column].value_counts()
    counts.plot(
        kind="bar", title=title, xlabel=xlabel, ylabel="Number of visits", color=color
    )
    plt.tight_layout()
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
