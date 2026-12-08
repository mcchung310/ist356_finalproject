import pandas as pd
import re

# 1. LOAD THE DATA
df = pd.read_excel("data/raw/survey_raw.xlsx")
print(df.shape)
print(df.columns.tolist())

# 2. SHORTEN THE COLUMN NAMES
def short_name(col):
    '''Shorten a Google Forms column name.
    
        Grabs just the text inside [brackets], e.g.
        "Rate your agreement... [I fear AI.]" -> "I fear AI."
        If there are no brackets, returns the name with extra spaces removed.
        '''
    match = re.search(r"\[(.*)\]", col)
    return match.group(1).strip() if match else col.strip()

df = df.rename(columns=short_name)

# 3. TURN AGREE/DISAGREE ANSWERS INTO NUMBERS
agree = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
cols = ["I fear AI.", "I trust AI.", "AI will destroy humankind."]
df[cols] = df[cols].apply(lambda c: c.map(agree))

# 4. LABEL EACH PERSON'S GENERATION
gen = {"18 - 29 years old (born 1997-2008)": "Gen Z",
       "30 - 45 years old (born 1981-1996)": "Millennial",
       "46 - 61 years old (born 1965-1980)": "Gen X",
       "62 - 80 years old (born 1946-1964)": "Boomer"}
df["generation"] = df["What is your age group?"].map(gen)

print(df.groupby("generation")[cols].mean().round(2))