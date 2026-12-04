# MetroCare Hospital – Emergency Room analysis

Python project that automates the consolidation and analysis of the emergency room data of **MetroCare Community Hospital** (Use Case 02, 2026 HIDS – Python programming class, emlyon).

## Context

Until now, the hospital team consolidated and analysed its emergency room data by hand in Excel. This workflow led to manual errors and took a lot of time.

This project replaces that workflow with a Python pipeline that:

1. assembles the source files into one table,
2. exports that table to Excel for the rest of the team,
3. answers the questions of the Data Team and of the operational team,
4. draws the requested charts,
5. exports the analysis tables (Excel) and the charts (PNG) for the committee board presentation,
6. makes everything available online in a Streamlit app.

## Objectives and status

| Objective | What was asked | Status | Where |
|---|---|---|---|
| 1. Automate the consolidation | Assemble the 3 files into 1 unique table | ✅ Done | `clean_data()` in `Final_script.py` |
| | Export the resulting table to Excel | ✅ Done | `data/HospitalER-Final.xlsx`, and download button in the app |
| 2. Answer the questions | Technical questions 1 to 4 (shapes, column names, top 5 / last 5 lines) | ✅ Done | `technical_questions()` |
| | Technical question 5 (general statistical description) | ✅ Done | `technical_questions()` |
| | Business questions 1 to 5 | ✅ Done | `business_questions()` |
| 3. Graph analysis | Number of visits per gender, number of visits per department | ✅ Done | `business_questions()` and the Streamlit app |
| 4. Export the analysis | Export the analysis tables and graphs to Excel / PNG | ✅ Done | `export_analysis()` → `outputs/` |

## Data

Three source files, downloaded from the course repository with `scripts/download_data.py` into `data/` (this folder is not tracked by Git):

| File | Content | Size |
|---|---|---|
| `HospitalER-Part1.csv` | Emergency room visits, part 1 (separator `;`) | 6,539 rows × 13 columns |
| `HospitalER-Part2.csv` | Emergency room visits, part 2 (separator `;`) | 2,677 rows × 13 columns |
| `Mapping_Table_Hospital.xlsx` | Gender codes → labels (`M` → `Male`, `F` → `Female`…) | 3 rows × 2 columns |

The two CSV files have the same columns, so they are **concatenated** (stacked). The mapping table is then **merged** on `patient_gender` to add the `patient_gender_description` column.

**Final table:** 9,216 rows × 14 columns. Each row is one visit.

## Project structure

```
Project/
├── data/                     # source files and exported Excel (not tracked by Git)
├── outputs/                  # exported analysis: Excel tables and PNG charts
├── scripts/
│   ├── download_data.py      # downloads the course dataset into data/
│   ├── Base_Project.py       # first version: the whole analysis, cell by cell
│   ├── Final_script.py       # the same analysis, organised into reusable functions
│   ├── Reduced_script.py     # short script that runs the analysis with a few lines
│   └── streamlit_app.py      # web app: upload files, concatenate / merge, get the answers
├── pyproject.toml            # dependencies (managed with uv)
└── uv.lock
```

### How the code evolved

1. **`Base_Project.py`**: the first working version, written step by step in `# %%` cells.
2. **`Final_script.py`**: the repeated steps were turned into functions (loading, cleaning, questions, charts), so the same code is written only once.
3. **`Reduced_script.py`**: thanks to these functions, the whole analysis now runs with a few lines.
4. **`streamlit_app.py`**: the same logic in a web page, so anyone can upload their own files and get the answers without writing code.

## Installation

```bash
git clone https://github.com/arthur-maire/Project.git
cd Project
uv sync
```

Then download the data:

```bash
# Windows
cd scripts ; uv run download_data.py ; cd ..

# macOS / Linux
cd scripts && uv run download_data.py && cd ..
```

## Usage

### Option 1: the reduced script (VS Code)

Open `scripts/Reduced_script.py` in VS Code and click **Run All** (or **Run Cell** on each `# %%` cell). It displays, in order:

1. the final board,
2. the answers to the technical questions,
3. the answers to the business questions, with the two charts.

It also writes `data/HospitalER-Final.xlsx`, and the last cell exports the analysis to the `outputs/` folder (see below).

```python
from Final_script import business_questions, clean_data, display_final_board, technical_questions

df_final, original_dfs = clean_data(
    er_paths=["../data/HospitalER-Part1.csv", "../data/HospitalER-Part2.csv"],
    mapping_path="../data/Mapping_Table_Hospital.xlsx",
    output_path="../data/HospitalER-Final.xlsx",
)

display_final_board(df_final)
technical_questions(original_dfs, df_final)
business_questions(df_final)
export_analysis(original_dfs, df_final, output_dir="../outputs")
```

> If you edit `Final_script.py`, save it and restart the kernel (**Restart** button) before running again. Otherwise Python keeps the old version in memory.

### Exported files (Objective 4)

`export_analysis()` creates, in the `outputs/` folder, files ready to be inserted in the PowerPoint for the committee board:

| File | Content |
|---|---|
| `HospitalER-Analysis.xlsx` | One sheet per answer: *Shapes*, *Column names*, *Top 5 lines*, *Last 5 lines*, *Statistics*, *Business summary*, *Visits per gender*, *Top 3 departments* |
| `visits_per_gender.png` | Bar chart of the number of visits per gender |
| `visits_per_department.png` | Bar chart of the number of visits per department |

### Option 2: the Streamlit app

```bash
uv run streamlit run scripts/streamlit_app.py
```

The app opens at `http://localhost:8501`:

1. **Load the data**: drop one or more CSV / Excel files to concatenate, and optionally a table to merge.
2. **Concatenate**: the files are stacked; an error message is shown if their columns do not match.
3. **Merge**: choose the common column and the type of merge (`left` or `inner`).
4. **Results**, in three tabs:
   - *Final board*: the final table, with an Excel download button;
   - *Questions from technical team*;
   - *Questions from business team*: choose the columns to use (the hospital columns are pre-selected), then read the answers and the charts.

The app works with any CSV or Excel files, not only the hospital data.

## Functions (`scripts/Final_script.py`)

| Function | Role |
|---|---|
| `load_csv_files(paths)` | Reads several CSV files (separator `;`) and returns them in a list |
| `concatenate_dataframes(dataframes)` | Stacks the tables after checking they have the same column names |
| `add_gender_description(df, mapping)` | Merges the mapping table and places `patient_gender_description` in 4th position |
| `clean_data(er_paths, mapping_path, output_path)` | Runs the whole consolidation, exports the Excel file, returns the final table and the original tables |
| `display_final_board(df_final)` | Returns the final table for display |
| `technical_questions(original_dfs, df_final)` | Answers the Data Team's 5 questions (including the statistical description) as a Question / Answer table |
| `business_questions(df_final, show_charts=True)` | Answers the operational team's questions and draws the two charts |
| `to_question_table(answers)` | Turns a `{question: answer}` dictionary into a Question / Answer table |
| `plot_visits(df, column, title, xlabel, color, save_path=None)` | Bar chart of the number of visits per value of a column; saved as PNG when `save_path` is given |
| `export_analysis(original_dfs, df_final, output_dir)` | Exports the analysis tables to one Excel file and the two charts to PNG files |

## Results

### Technical questions (Data Team)

| Question | Answer |
|---|---|
| Lines and columns | Part 1: 6,539 × 13 · Part 2: 2,677 × 13 · Mapping: 3 × 2 · **Final: 9,216 × 14** |
| Column names | `date`, `patient_id`, `patient_gender`, `patient_gender_description`, `patient_birthday_year`, `date_year_admission`, `date_year_birthday`, `patient_sat_score_on_20`, `patient_first_inital`, `patient_last_name`, `patient_race`, `patient_admin_flag`, `patient_waittime`, `department_referral` |
| Top 5 / last 5 lines | Displayed by `technical_questions()` |
| Statistical description | `describe(include="all")`: count, mean, min, max, quartiles for numeric columns; number of unique values and most frequent value for text columns |

### Business questions (operational team)

| Question | Answer |
|---|---|
| Number of visits | **9,216** |
| Visits per gender | Male: **4,705** · Female: **4,487** · Not communicated: 24 |
| Top 3 departments | General Practice: **1,840** · Orthopedics: **995** · Physiotherapy: **276** |
| Average patient satisfaction | **9.98 / 20** |
| Average waiting time | **35.26 minutes** |

Notes:
- Only 2,517 visits out of 9,216 have a satisfaction score; the average is computed on these visits only.
- Visits without a department referral (`None`) are not counted in the top 3.

## Tools

Python 3.15, pandas, matplotlib, openpyxl, Streamlit, uv.

## Author

Arthur Maire – arthur.maire@edu.em-lyon.com
