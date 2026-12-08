import pandas as pd
import re

df = pd.read_excel("data/raw/survey_raw.xlsx")

# 1. Shorten the long Google Forms column names
def short_name(col):
    '''Shorten a Google Forms column name.

    Grabs just the text inside [brackets], e.g.
    "Rate your agreement... [I fear AI.]" -> "I fear AI."
    If there are no brackets, returns the name with extra spaces removed.
    '''
    match = re.search(r"\[(.*)\]", col)
    return match.group(1).strip() if match else col.strip()

df = df.rename(columns=short_name)

# 2. Give every column a short, code-friendly name
rename_map = {
    "Timestamp": "timestamp",
    "How often do you use AI tools?": "ai_freq",
    "How would you describe your knowledge of AI?": "ai_know",
    "How often do you check information from AI tools against another source?": "ai_verify",
    "What do you use AI tools for most often?": "ai_use_for",
    "I fear AI.": "att_fear",
    "I trust AI.": "att_trust",
    "AI will destroy humankind.": "att_destroy",
    "AI will benefit humankind.": "att_benefit",
    "AI will cause many job losses.": "att_jobs",
    "AI will do more good than harm for society.": "att_goodharm",
    "AI makes it harder to know what’s real online.": "att_real",
    "Recommending music, shows, or videos to you.": "cf_recs",
    "Writing emails for you.": "cf_email",
    "Screening your job applications when you apply for a job.": "cf_jobscreen",
    "Helping a doctor diagnose a medical condition you have.": "cf_medical",
    "Driving a car you are in.": "cf_driving",
    "Writing a news article you read.": "cf_news",
    "Playing a character in a TV show or movie you watch.": "cf_actor",
    "What is your age group?": "age_group",
    "Which best describes your gender?": "gender",
    "What is the highest level of education you have completed?": "education",
    "Which best describes your current employment status?": "employment",
}
df = df.rename(columns=rename_map)
print("Columns not renamed:", [c for c in df.columns if c not in rename_map.values()])

# 3. Turn answer text into numbers
agree = {"Strongly disagree": 1, "Disagree": 2, "Neither agree nor disagree": 3,
         "Agree": 4, "Strongly agree": 5}
comfort = {"Not comfortable at all": 1, "Slightly comfortable": 2,
           "Moderately comfortable": 3, "Very comfortable": 4, "Extremely comfortable": 5}

att_cols = [c for c in df.columns if c.startswith("att_")]
cf_cols = [c for c in df.columns if c.startswith("cf_")]

df[att_cols] = df[att_cols].apply(lambda col: col.map(agree))
df[cf_cols] = df[cf_cols].apply(lambda col: col.map(comfort))

# 4. Reverse-code the "positive" statements so 5 always = more skeptical
for col in ["att_trust", "att_benefit", "att_goodharm"]:
    df[col + "_r"] = 6 - df[col]

skep_cols = ["att_fear", "att_destroy", "att_jobs", "att_real",
             "att_trust_r", "att_benefit_r", "att_goodharm_r"]
df["skep_score"] = df[skep_cols].mean(axis=1).round(2)
df["comfort_score"] = df[cf_cols].mean(axis=1).round(2)

# 5. Age group -> generation
gen = {"18 - 29 years old (born 1997-2008)": "Gen Z",
       "30 - 45 years old (born 1981-1996)": "Millennial",
       "46 - 61 years old (born 1965-1980)": "Gen X",
       "62 - 80 years old (born 1946-1964)": "Boomer"}
df["generation"] = df["age_group"].map(gen)

# Check for anything that didn't map (shows up as blank / NaN)
print("Missing values after recoding:")
print(df[att_cols + cf_cols + ["generation"]].isna().sum().loc[lambda s: s > 0])

print(df.groupby("generation")[["skep_score", "comfort_score"]].mean().round(2))
print(df["generation"].value_counts())

# 6. DROP PRIVATE COLUMNS AND SAVE THE CLEAN FILE
drop_cols = ["timestamp",
             "I am 18 or older, have read the information above, and agree to participate.",
             "What’s one experience, or something you’ve seen or heard, that has shaped how you feel about AI?",
             "How, if at all, do you think your age or generation shapes how you view AI?"]
df = df.drop(columns=drop_cols)
df.to_csv("data/clean/survey_clean.csv", index=False)
print("Saved", df.shape)