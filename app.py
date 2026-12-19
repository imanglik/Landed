import pandas as pd
import streamlit as st

from scoring import score_areas

st.title("Landed")
st.write("Find your neighborhood in a new city.")

df = pd.read_csv("data/tracts.csv")

area = st.selectbox("Where are you moving?", sorted(df["area"].unique()))

st.subheader("What matters to you?")
weights = {
    "affordability": st.slider("Low rent", 0, 10, 7),
    "age_match": st.slider("Neighbors around my age", 0, 10, 5),
    "income": st.slider("Higher-income area", 0, 10, 3),
}
target_age = st.number_input("Your age", 18, 90, 27)

results = score_areas(df[df["area"] == area], weights, target_age)

st.subheader("Your top matches")
st.dataframe(
    results[["NAME", "score", "median_rent", "median_income", "median_age"]].head(15),
    hide_index=True,
)