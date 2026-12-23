import pandas as pd
import streamlit as st

from scoring import score_areas

st.title("Landed")
st.write("Find your neighborhood in a new city.")

df = pd.read_csv("data/areas.csv")
df["tract"] = df["NAME"].str.split(";").str[0].str.replace("Census ", "")

area = st.selectbox("Where are you moving?", sorted(df["area"].unique()))

st.subheader("What matters to you?")
weights = {
    "affordability": st.slider("Low rent", 0, 10, 7),
    "metro_score": st.slider("Close to the Metro", 0, 10, 7),
    "restaurants_score": st.slider("Restaurants and cafes", 0, 10, 5),
    "nightlife_score": st.slider("Bars and nightlife", 0, 10, 5),
    "grocery_score": st.slider("Grocery stores nearby", 0, 10, 5),
    "age_match": st.slider("Neighbors around my age", 0, 10, 3),
    "income": st.slider("Higher-income area", 0, 10, 0),
}
target_age = st.number_input("Your age", 18, 90, 27)

results = score_areas(df[df["area"] == area], weights, target_age)

st.subheader("Your top matches")
st.dataframe(
    results[
        ["neighborhood", "tract", "score", "median_rent", "metro", "restaurants", "nightlife", "grocery"]
    ].head(15),
    hide_index=True,
)

st.subheader("Where they are")
st.map(results.head(15), latitude="lat", longitude="lon")

st.subheader("Why it ranked here")
choice = st.selectbox("Pick an area", results.head(15)["tract"])
picked = results[results["tract"] == choice]
labels = {
    "affordability": "Low rent",
    "metro_score": "Metro",
    "restaurants_score": "Restaurants",
    "nightlife_score": "Nightlife",
    "grocery_score": "Grocery",
    "age_match": "Age match",
    "income": "Income",
}
factors = list(weights.keys())
breakdown = picked[factors].iloc[0].rename(labels)
st.bar_chart(breakdown, horizontal=True)