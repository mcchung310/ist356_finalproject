import pandas as pd
import plotly.express as px
import streamlit as st

df = pd.read_csv("data/clean/survey_clean.csv")

att_cols = ["att_fear", "att_trust", "att_destroy", "att_benefit",
            "att_jobs", "att_goodharm", "att_real"]

long_df = df.melt(id_vars=["generation"], value_vars=att_cols,
                  var_name="statement", value_name="score")
avg = long_df.groupby(["generation", "statement"], as_index=False)["score"].mean()

st.title("AI Attitudes by Generation (rough draft)")
fig = px.bar(avg, x="statement", y="score", color="generation", barmode="group")
st.plotly_chart(fig)