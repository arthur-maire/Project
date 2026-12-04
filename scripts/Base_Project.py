# %%
!uv add openpyxl

# %%
from re import M

import pandas as pd
import matplotlib.pyplot as plt

# %%
df_HospitalER1 = pd.read_csv('../data/HospitalER-Part1.csv', sep=";")

# %%
df_HospitalER2 = pd.read_csv('../data/HospitalER-Part2.csv', sep=";")

# %%
df_Mapping = pd.read_excel('../data/Mapping_Table_Hospital.xlsx')

# %%
print("Emergency Room 1 :", df_HospitalER1.shape)
print("Emergency Room 2 :", df_HospitalER2.shape)
print("Mapping :", df_Mapping.shape)

# %%
df_HospitalER1.head()

# %%
df_HospitalER2.head()

# %%
df_Mapping.head()

# %%
df_HospitalER = pd.concat([df_HospitalER1, df_HospitalER2], axis=0, ignore_index=True)

# %%
df_HospitalER.head()

# %%
df_Mapping = df_Mapping.set_index("patient_gender")

# %%
df_final_HospitalER = df_HospitalER.join(df_Mapping, on="patient_gender")

# %%
df_final_HospitalER.insert(3, "patient_gender_description", df_final_HospitalER.pop("patient_gender_description"))

# %%
df_final_HospitalER.head()

# %%

df_final_HospitalER.to_excel('../data/HospitalER-Final.xlsx', index=False)

# %%
HospitalER_lines_columns = df_final_HospitalER.shape
df_final_HospitalER.shape

# %%
HospitalER_columns = df_final_HospitalER.columns.tolist()
df_final_HospitalER.columns
# %%
HospitalER_head = df_final_HospitalER.head(5)
df_final_HospitalER.head(5)
# %%
HospitalER_tail = df_final_HospitalER.tail(5)
df_final_HospitalER.tail(5)
# %%
df_final_HospitalER.describe()

# How many visits were there at the hospital ?
# %%
print(f"The number of visits at the hospital is: {df_final_HospitalER['patient_id'].nunique()}")
number_visits = df_final_HospitalER['patient_id'].nunique()
# How many visits per gender (M/F) do we have at the hospital ?
# %%
print(f"The number of visits for Male is: {df_final_HospitalER['patient_gender_description'].value_counts()['Male']}")
print(f"The number of visits for Female is: {df_final_HospitalER['patient_gender_description'].value_counts()['Female']}")
visits_per_gender = df_final_HospitalER["patient_gender"].value_counts()
# What are the top 3 deparments with the most visits at the hospital ?

# %%
print(f"The top 3 departments with the most visits are:{df_final_HospitalER['department_referral'].value_counts().head(3)}")
top_3_departments = df_final_HospitalER["department_referral"].value_counts().head(3)
# What is the average satisfaction of the patient ?

# %%
print(f"The average satisfaction of the patient is: {df_final_HospitalER['patient_sat_score_on_20'].mean()}", 'out of 20')
avg_satisfaction = round(df_final_HospitalER["patient_sat_score_on_20"].mean(), 2)
# What is the average waiting time of the patient ?

# %%
print(f"The average waiting time of the patient is: {df_final_HospitalER['patient_waittime'].mean()}", 'minutes')
avg_waiting_time = round(df_final_HospitalER["patient_waittime"].mean(), 2)
# %%
# %%
dict_analysis = {
    # Technical questions from the Data Team
    "What is the number of lines and columns in our original datasets and in our final dataset": HospitalER_lines_columns,
    "What are the column names in the final dataset": HospitalER_columns,
    "What are the top 5 lines of our dataset": HospitalER_head,
    "What are the last 5 lines of our dataset": HospitalER_tail,

    # Business questions from the operational team
    "How many visits were there at the hospital": number_visits,
    "How many visits per gender (M / F) do we have at the hospital": visits_per_gender,
    "What are the top 3 departments with the most number of visits": top_3_departments,
    "What is the average satisfaction of the patient": avg_satisfaction,
    "What is the average waiting time of the patient": avg_waiting_time,
}

# %%
Question_resume = pd.DataFrame(list(dict_analysis.items()), columns=['Question', 'Answer'])
Question_resume.head(10)
# Make a graph of the number of visits per gender :
# %%
df_final_HospitalER['patient_gender_description'].value_counts().plot(kind='bar', title='Number of visits per gender', xlabel='Gender', ylabel='Number of visits')

# Make a graph of the number of visits per department :
# %%
df_final_HospitalER['department_referral'].value_counts().plot(kind='bar', title='Number of visits per department', xlabel='Department', ylabel='Number of visits', color='blue'  )

# %%
