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
| 4. Export the analysis | Export the analysis tables and graphs to Excel / PNG | ✅ Done | `export_analysis()` → `outputs/`, and download buttons in the app |
| Bonus: Streamlit app | Make the whole analysis available in a web page | ✅ Done | `scripts/app.py` (3 pages) |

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
│   ├── app.py                # Streamlit app: entry point (sidebar + navigation)
│   ├── app_utils.py          # Streamlit app: cached loading, answers, charts, exports
│   ├── requirements.txt      # dependencies for an online deployment (Streamlit Cloud)
│   └── views/                # Streamlit app: one file per page
│       ├── presentation.py   #   page 1 - project overview
│       ├── questions.py      #   page 2 - answers to the two teams
│       └── data_and_charts.py#   page 3 - final table, charts and downloads
├── pyproject.toml            # dependencies (managed with uv)
└── uv.lock
```

### How the code evolved

1. **`Base_Project.py`**: the first working version, written step by step in `# %%` cells.
2. **`Final_script.py`**: the repeated steps were turned into functions (loading, cleaning, questions, charts), so the same code is written only once.
3. **`Reduced_script.py`**: thanks to these functions, the whole analysis now runs with a few lines.
4. **Streamlit app (`app.py`, `app_utils.py`, `views/`)**: the same functions in a web page, so anyone can read the answers, see the charts and download the exports without writing code. The app imports `Final_script.py`: no calculation is written twice.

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

From the project root:

```bash
uv run streamlit run scripts/app.py
```

(`streamlit` and `altair` are already listed in `pyproject.toml`, so `uv sync` installs them.)

The app opens at `http://localhost:8501`. Stop it with **Ctrl + C** in the terminal.

#### Data source (sidebar)

- **Course data (data folder)**: the app reads the 3 files from `data/`. This option only appears when the folder contains them.
- **Upload my own files**: drop one or more ER CSV files (separator `;`) and the gender mapping Excel file. Every page updates automatically. If the CSV files do not have the same columns, an error message is shown instead of a crash.

#### The three pages

| Page | Content |
|---|---|
| 🏥 **Project overview** | Context of the hospital, the 4 objectives, the move from notebook to functions, a diagram of the pipeline (concatenate → merge → final table → answers and exports) and key figures |
| ❓ **Team questions** | Two tabs. *Data team*: shapes of every table (with a check that no line was lost by the merge), column names, top 5 / last 5 lines, statistical description (all columns or numeric only). *Operational team*: number of visits, visits per gender (with the share of each), top 3 departments, average satisfaction and average waiting time, with notes on missing values |
| 📊 **Final table & charts** | The consolidated table with gender and department filters, Excel download of the full table, the two interactive charts (hover a bar to read its value), the numbers behind the charts, and the downloads of `export_analysis()`: `HospitalER-Analysis.xlsx` and the two PNG charts |

#### How the app is built

| File | Role |
|---|---|
| `app.py` | Sets up the page, builds the sidebar (data source), stores the tables in `st.session_state` so every page can use them, and declares the 3 pages with `st.navigation` |
| `app_utils.py` | Calls the functions of `Final_script.py` (`load_csv_files`, `concatenate_dataframes`, `add_gender_description`, `export_analysis`). Loading and exports are cached with `@st.cache_data`, so the files are read only once. Also holds the small helpers for the answers and the Altair bar charts |
| `views/*.py` | One file per page, only display code |

Streamlit re-runs the script from top to bottom at each click: the cache and `st.session_state` keep the data in memory between runs.

#### Deploy online (Streamlit Community Cloud)

1. Push the project to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create an app with **Main file path** = `scripts/app.py`. The dependencies are read from `scripts/requirements.txt`.
3. The `data/` folder is not tracked by Git, so the online app starts in **Upload my own files** mode. To show the course data directly, put the 3 files in a `scripts/data/` folder and commit them: the app also looks there.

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

Python 3.15, pandas, matplotlib, openpyxl, Streamlit, Altair, uv.

## Author

Arthur Maire – arthur.maire@edu.em-lyon.com
