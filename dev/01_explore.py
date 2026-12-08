import pandas as pd
import re

df = pd.read_excel("data/raw/survey_raw.xlsx")
print(df.shape)
print(df.columns.tolist())

def short_name(col):
    match = re.search(r"\[(.*)\]", col)
    return match.group(1).strip() if match else col.strip()

df = df.rename(columns=short_name)

agree = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
cols = ["I fear AI.", "I trust AI.", "AI will destroy humankind."]
df[cols] = df[cols].apply(lambda c: c.map(agree))

gen = {"18 - 29 years old (born 1997-2008)": "Gen Z",
       "30 - 45 years old (born 1981-1996)": "Millennial",
       "46 - 61 years old (born 1965-1980)": "Gen X",
       "62 - 80 years old (born 1946-1964)": "Boomer"}
df["generation"] = df["What is your age group?"].map(gen)

print(df.groupby("generation")[cols].mean().round(2))