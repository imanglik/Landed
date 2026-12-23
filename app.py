import pandas as pd
import streamlit as st

from scoring import score_areas

st.title("Landed")
st.write("Find your neighborhood in a new city.")

df = pd.read_csv("data/areas.csv")
df["tract"] = df["NAME"].str.split(";").str[0].str.replace("Census ", "")

area = st.sidebar.selectbox("Where are you moving?", sorted(df["area"].unique()))

st.sidebar.subheader("What matters to you?")
weights = {
    "affordability": st.sidebar.slider("Low rent", 0, 10, 7),
    "metro_score": st.sidebar.slider("Close to the Metro", 0, 10, 7),
    "restaurants_score": st.sidebar.slider("Restaurants and cafes", 0, 10, 5),
    "nightlife_score": st.sidebar.slider("Bars and nightlife", 0, 10, 5),
    "grocery_score": st.sidebar.slider("Grocery stores nearby", 0, 10, 5),
    "age_match": st.sidebar.slider("Neighbors around my age", 0, 10, 3),
    "income": st.sidebar.slider("Higher-income area", 0, 10, 0),
}
target_age = st.sidebar.number_input("Your age", 18, 90, 27)

results = score_areas(df[df["area"] == area], weights, target_age)

st.subheader("Your top matches")
columns = {
    "neighborhood": "Neighborhood",
    "tract": "Tract",
    "score": "Match score",
    "median_rent": "Median rent ($)",
    "metro": "Metro stations",
    "restaurants": "Restaurants",
    "nightlife": "Bars",
    "grocery": "Grocery stores",
}
table = results[list(columns.keys())].head(15).rename(columns=columns)
st.dataframe(table, hide_index=True)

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